"""
Discord Mesaj Temizleyici
-------------------------
Secilen bir sohbette SADECE kendi attigin mesajlari siler.

UYARI: Discord, kullanici hesaplarinin API ile otomatize edilmesini (self-bot)
Hizmet Sartlari'nda yasaklar. Kendi mesajlarini siliyor olsan bile hesabin
askiya alinabilir. Kullanim tamamen kendi sorumlulugundadir.

Bu program hicbir veriyi diske yazmaz. Token yalnizca bellekte tutulur.
"""

import datetime
import json
import queue
import threading
import time
import tkinter as tk
import urllib.error
import urllib.request
import webbrowser
from tkinter import messagebox, ttk

from i18n import DILLER, Ceviri
from usdt_yol import USDT_YOLLARI
from tema import (R, YAZI, YAZI_TEK, Anahtar, Bilgi, Buton, Giris,
                  Ilerleme, Istatistik, KaydirilabilirCerceve, Kart,
                  TarihSecici, pencere_ikonu, yuvarlak_dikdortgen)

SURUM = "v1.25"

API = "https://discord.com/api/v10"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# Sistem mesajlari silinemez; yalnizca bu tipler denenir
SILINEBILIR_TIPLER = {0, 19, 20, 21, 23}

# Bagis
BAGIS_LINKI = "https://donate.bynogame.com/klevian"
CUZDAN = "0x413c2983959c53caa9ed07cae1e28f8da995257c"  # USDT / BEP20 (BSC)

# Dipnotun ingilizce ikinci satiri icin soluk kirmizi
DIPNOT_SOLUK = "#8E3138"


def buyuk_harf(metin, dil):
    """Buyuk harfe cevirir; Turkce'de i -> I degil, i -> İ olur."""
    if dil == "tr":
        metin = metin.replace("i", "İ").replace("ı", "I")
    return metin.upper()



def _nakit_simgesi(tuval, cx, cy, cap):
    """Nakit rozeti: banknot (cerceve + ortada madeni para + kenar noktalari).

    Lira isaretini cizgiyle cizmek okunakli cikmadigi icin evrensel olarak
    anlasilan banknot bicimi tercih edildi.
    """
    yg = cap * 0.32          # yarim genislik
    yy = cap * 0.20          # yarim yukseklik
    k = max(int(cap * 0.05), 2)
    yuvarlak_dikdortgen(tuval, cx - yg, cy - yy, cx + yg, cy + yy,
                        cap * 0.06, fill="", outline="#FFFFFF", width=k)
    r = yy * 0.42
    tuval.create_oval(cx - r, cy - r, cx + r, cy + r,
                      outline="#FFFFFF", width=k)
    nokta = k * 0.55
    for x in (cx - yg * 0.66, cx + yg * 0.66):
        tuval.create_oval(x - nokta, cy - nokta, x + nokta, cy + nokta,
                          fill="#FFFFFF", outline="")


def _usdt_simgesi(tuval, cx, cy, cap):
    """USDT (Tether) rozeti: resmi logo yolundan cizilir, daireyi tam doldurur."""
    for yol in USDT_YOLLARI:
        noktalar = []
        for i in range(0, len(yol), 2):
            # yol 0-1 arasi normalize; daireyi tam kaplayacak sekilde olcekle
            noktalar.append(cx + (yol[i] - 0.5) * cap)
            noktalar.append(cy + (yol[i + 1] - 0.5) * cap)
        tuval.create_polygon(noktalar, fill="#FFFFFF", outline="")


def mesaj_tarihi(mesaj):
    """Discord mesajinin gonderim zamanini timezone'suz datetime olarak verir."""
    ham = mesaj.get("timestamp")
    if not ham:
        return None
    try:
        return datetime.datetime.fromisoformat(
            ham.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


class ApiHatasi(Exception):
    pass


class Api:
    """Discord REST API icin ince sarmalayici."""

    def __init__(self, token, cev):
        self.token = token
        self.cev = cev

    def _istek(self, yontem, yol):
        istek = urllib.request.Request(API + yol, method=yontem)
        istek.add_header("Authorization", self.token)
        istek.add_header("User-Agent", UA)
        try:
            with urllib.request.urlopen(istek, timeout=30) as yanit:
                ham = yanit.read()
                return yanit.status, (json.loads(ham) if ham else None)
        except urllib.error.HTTPError as e:
            ham = e.read()
            try:
                govde = json.loads(ham) if ham else None
            except ValueError:
                govde = None
            return e.code, govde
        except urllib.error.URLError as e:
            raise ApiHatasi(self.cev.t("err_conn", reason=e.reason))

    def al(self, yol):
        """GET; hiz sinirinda bekleyip tekrar dener."""
        for _ in range(6):
            durum, govde = self._istek("GET", yol)
            if durum == 429:
                time.sleep(float((govde or {}).get("retry_after", 2)) + 0.4)
                continue
            if durum in (200, 204):
                return govde
            raise ApiHatasi(self.cev.t("err_http", code=durum,
                                       msg=(govde or {}).get("message", "")))
        raise ApiHatasi(self.cev.t("err_ratelimit"))

    def mesaj_sil(self, kanal_id, mesaj_id):
        """('ok'|'atla'|'bekle'|'hata', ek_bilgi) dondurur."""
        durum, govde = self._istek("DELETE",
                                   f"/channels/{kanal_id}/messages/{mesaj_id}")
        if durum == 429:
            return "bekle", float((govde or {}).get("retry_after", 2)) + 0.4
        if durum in (200, 204):
            return "ok", None
        if durum == 404:
            return "atla", self.cev.t("skip_gone")
        if durum == 403:
            return "atla", self.cev.t("skip_noperm")
        return "hata", self.cev.t("err_http", code=durum,
                                  msg=(govde or {}).get("message", ""))


class Isci(threading.Thread):
    """Mesajlari tarar ve siler; ilerlemeyi kuyruk uzerinden arayuze bildirir."""

    def __init__(self, api, kanal_id, ayarlar, kuyruk, durdur, cev):
        super().__init__(daemon=True)
        self.api = api
        self.kanal_id = kanal_id
        self.ayarlar = ayarlar
        self.kuyruk = kuyruk
        self.durdur = durdur
        self.cev = cev

    def yaz(self, metin, etiket="bilgi"):
        self.kuyruk.put(("kayit", (metin, etiket)))

    def run(self):
        try:
            self._calis()
        except ApiHatasi as e:
            self.yaz(self.cev.t("log_err", msg=e), "hata")
        except Exception as e:  # arayuz kilitlenmesin
            self.yaz(self.cev.t("log_err", msg=f"{type(e).__name__}: {e}"), "hata")
        finally:
            self.kuyruk.put(("bitti", None))

    def _calis(self):
        t = self.cev.t
        ben = self.api.al("/users/@me")
        benim_id = ben["id"]
        deneme = self.ayarlar["deneme"]
        gecikme = self.ayarlar["gecikme"]
        limit = self.ayarlar["limit"]
        filtre = self.ayarlar["filtre"].lower().strip()
        bas_tarih = self.ayarlar.get("bas_tarih")
        bit_tarih = self.ayarlar.get("bit_tarih")

        self.yaz(t("log_account", name=ben.get("username"), id=benim_id), "baslik")
        self.yaz(t("log_mode_dry") if deneme else t("log_mode_real"),
                 "uyari" if deneme else "hata")

        onceki = None
        tarandi = silindi = atlandi = basarisiz = 0

        while not self.durdur.is_set():
            yol = f"/channels/{self.kanal_id}/messages?limit=100"
            if onceki:
                yol += f"&before={onceki}"
            grup = self.api.al(yol)
            if not grup:
                self.yaz(t("log_end"), "bilgi")
                break

            onceki = grup[-1]["id"]
            tarandi += len(grup)

            for mesaj in grup:
                if self.durdur.is_set():
                    break
                if mesaj["author"]["id"] != benim_id:
                    continue
                if mesaj.get("type", 0) not in SILINEBILIR_TIPLER:
                    continue
                gonderim = mesaj_tarihi(mesaj)
                if gonderim:
                    # yeniden eskiye tariyoruz: baslangictan eskiye dustuysek biter
                    if bas_tarih and gonderim < bas_tarih:
                        self.durdur.set()
                        break
                    if bit_tarih and gonderim > bit_tarih:
                        continue

                icerik = mesaj.get("content", "")
                if filtre and filtre not in icerik.lower():
                    continue

                onizleme = icerik.replace("\n", " ")[:64] or t("no_content")

                if deneme:
                    silindi += 1
                    self.yaz(t("log_would", preview=onizleme), "uyari")
                else:
                    sonuc, bilgi = self.api.mesaj_sil(self.kanal_id, mesaj["id"])
                    while sonuc == "bekle":
                        self.yaz(t("log_ratelimit", sec=bilgi), "uyari")
                        time.sleep(bilgi)
                        if self.durdur.is_set():
                            break
                        sonuc, bilgi = self.api.mesaj_sil(self.kanal_id, mesaj["id"])
                    if sonuc == "ok":
                        silindi += 1
                        self.yaz(t("log_deleted", n=silindi, preview=onizleme), "olumlu")
                    elif sonuc == "atla":
                        atlandi += 1
                        self.yaz(t("log_skipped", reason=bilgi, preview=onizleme), "bilgi")
                    elif sonuc == "hata":
                        basarisiz += 1
                        self.yaz(t("log_failed", reason=bilgi, preview=onizleme), "hata")
                    time.sleep(gecikme)

                self.kuyruk.put(("sayac", (tarandi, silindi, atlandi, basarisiz)))
                self.kuyruk.put(("ilerleme", (silindi, limit, gonderim,
                                              bas_tarih)))
                if limit and silindi >= limit:
                    self.yaz(t("log_limit", n=limit), "uyari")
                    self.durdur.set()
                    break

            self.kuyruk.put(("sayac", (tarandi, silindi, atlandi, basarisiz)))

        self.yaz(t("log_finish", scanned=tarandi, deleted=silindi,
                   skipped=atlandi, failed=basarisiz), "baslik")


class Uygulama(tk.Tk):
    def __init__(self, dil="tr"):
        super().__init__()
        self.cev = Ceviri(dil)
        self.api = None
        self.isci = None
        self.durdur = threading.Event()
        self.kuyruk = queue.Queue()
        self.kanallar = []
        self.sunucular = []
        self.gkanallar = []
        self._animasyon = None
        self._oran = None  # None = toplam bilinmiyor, kayan cubuk gosterilir

        self.configure(bg=R["zemin"])
        pencere_ikonu(self)
        self._pencereyi_yerlestir(1180, 960)
        self.minsize(1040, 780)
        self._ttk_temasi()
        self._arayuzu_kur()
        self._dilleri_uygula()

        self.after(100, self._kuyrugu_isle)
        self.protocol("WM_DELETE_WINDOW", self._kapat)

    def _pencereyi_yerlestir(self, istenen_g, istenen_y):
        """Pencereyi ekrana sigacak sekilde boyutlandirip ortalar.

        Gorev cubugu ve baslik cubugu icin pay birakilir; yoksa 1080p ekranda
        alt bar (bagis satiri) ekranin disinda kalabiliyor.
        """
        ekran_g, ekran_y = self.winfo_screenwidth(), self.winfo_screenheight()
        g = min(istenen_g, ekran_g - 60)
        y = min(istenen_y, ekran_y - 120)
        self.geometry(f"{g}x{y}+{max((ekran_g - g) // 2, 0)}+"
                      f"{max((ekran_y - 90 - y) // 2, 0)}")

    # ---------------- tema ----------------
    def _ttk_temasi(self):
        stil = ttk.Style(self)
        stil.theme_use("clam")
        stil.configure(
            "Koyu.TCombobox", fieldbackground=R["kart_ic"], background=R["kart_ic"],
            foreground=R["metin"], arrowcolor=R["solgun"], bordercolor=R["cizgi"],
            lightcolor=R["cizgi"], darkcolor=R["cizgi"], selectbackground=R["kart_ic"],
            selectforeground=R["metin"], padding=6)
        stil.map("Koyu.TCombobox",
                 fieldbackground=[("readonly", R["kart_ic"])],
                 bordercolor=[("focus", R["vurgu"])],
                 arrowcolor=[("hover", R["metin"])])
        self.option_add("*TCombobox*Listbox.background", R["kart_ic"])
        self.option_add("*TCombobox*Listbox.foreground", R["metin"])
        self.option_add("*TCombobox*Listbox.selectBackground", R["vurgu"])
        self.option_add("*TCombobox*Listbox.selectForeground", R["beyaz"])
        self.option_add("*TCombobox*Listbox.font", (YAZI, 10))

    # ---------------- arayuz ----------------
    def _arayuzu_kur(self):
        self._ust_bar()
        self._uyari_seridi()
        self._alt_bar()  # govde'den once: yoksa genisleyen govde yerini yer

        govde = tk.Frame(self, bg=R["zemin"])
        govde.pack(fill="both", expand=True, padx=18, pady=14)

        # sol sutun kaydirilabilir: kart eklendikce kisa ekranlarda tasmasin
        sol_sarmal = KaydirilabilirCerceve(govde, genislik=400)
        sol_sarmal.pack(side="left", fill="y", padx=(0, 14))
        sol = sol_sarmal.ic
        self._hesap_karti(sol)
        self._sohbet_karti(sol)
        self._ayarlar_karti(sol)

        sag = tk.Frame(govde, bg=R["zemin"])
        sag.pack(side="left", fill="both", expand=True)
        self._istatistikler(sag)
        self._eylem_cubugu(sag)
        self._kayit_karti(sag)

    def _ust_bar(self):
        bar = tk.Frame(self, bg=R["kart"], height=66)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        sol = tk.Frame(bar, bg=R["kart"])
        sol.pack(side="left", padx=20)
        tk.Frame(sol, bg=R["vurgu"], width=4, height=26).pack(side="left", pady=20)
        self.lbl_baslik = tk.Label(sol, bg=R["kart"], fg=R["metin"],
                                   font=(YAZI, 14, "bold"))
        self.lbl_baslik.pack(side="left", padx=(10, 0))
        tk.Label(sol, text=SURUM, bg=R["kart_ic"], fg=R["solgun"],
                 font=(YAZI, 8, "bold"), padx=8, pady=3).pack(side="left",
                                                              padx=(10, 0))

        sag = tk.Frame(bar, bg=R["kart"])
        sag.pack(side="right", padx=20)

        # dil secici (segmentli)
        self.dil_butonlari = {}
        kutu = tk.Frame(sag, bg=R["kart_ic"], highlightbackground=R["cizgi"],
                        highlightthickness=1)
        kutu.pack(side="right", padx=(16, 0))
        for kod, _ad in DILLER:
            b = tk.Label(kutu, text=kod.upper(), bg=R["kart_ic"], fg=R["solgun"],
                         font=(YAZI, 9, "bold"), padx=11, pady=6, cursor="hand2")
            b.pack(side="left")
            b.bind("<Button-1>", lambda _e, k=kod: self._dili_degistir(k))
            self.dil_butonlari[kod] = b

        # baglanti durumu rozeti
        self.durum_kutusu = tk.Frame(sag, bg=R["kart_ic"], highlightbackground=R["cizgi"],
                                     highlightthickness=1)
        self.durum_kutusu.pack(side="right")
        self.durum_nokta = tk.Canvas(self.durum_kutusu, width=10, height=10,
                                     bg=R["kart_ic"], highlightthickness=0)
        self.durum_nokta.pack(side="left", padx=(11, 0), pady=8)
        self._nokta = self.durum_nokta.create_oval(1, 1, 9, 9, fill=R["solgun"],
                                                   outline="")
        self.lbl_durum = tk.Label(self.durum_kutusu, bg=R["kart_ic"], fg=R["solgun"],
                                  font=(YAZI, 9, "bold"), padx=8, pady=6)
        self.lbl_durum.pack(side="left", padx=(0, 4))

    def _uyari_seridi(self):
        serit = tk.Frame(self, bg="#2A1D12", highlightbackground="#4A3520",
                         highlightthickness=1)
        serit.pack(fill="x", padx=18, pady=(14, 0))
        tk.Label(serit, text="⚠", bg="#2A1D12", fg=R["uyari"],
                 font=(YAZI, 12)).pack(side="left", padx=(12, 8), pady=9)
        self.lbl_uyari = tk.Label(serit, bg="#2A1D12", fg="#D9A566",
                                  font=(YAZI, 9), justify="left", anchor="w")
        self.lbl_uyari.pack(side="left", fill="x", expand=True, pady=9, padx=(0, 12))

    def _hesap_karti(self, ana):
        self.kart_hesap = Kart(ana, katlanabilir=True)
        self.kart_hesap.pack(fill="x", pady=(0, 12))
        g = self.kart_hesap.govde

        self.lbl_token = tk.Label(g, bg=R["kart"], fg=R["solgun"], font=(YAZI, 9))
        self.lbl_token.pack(anchor="w", pady=(0, 6))
        self.gir_token = Giris(g, gizli=True, genislik=34)
        self.gir_token.pack(fill="x")

        satir = tk.Frame(g, bg=R["kart"])
        satir.pack(fill="x", pady=(10, 0))
        self.btn_goster = Buton(satir, "", komut=self._token_gizle_goster,
                                genislik=96, yukseklik=38, dolgu=R["kart_ic"],
                                dolgu_hover=R["kart_hover"], yazi_rengi=R["metin"],
                                kenar=R["cizgi"], kalin=False)
        self.btn_goster.pack(side="left")
        self.btn_baglan = Buton(satir, "", komut=self.baglan, genislik=150,
                                yukseklik=38)
        self.btn_baglan.pack(side="right")

        self.btn_token_yardim = Buton(
            g, "", komut=self._token_rehberi_ac, genislik=368, yukseklik=32,
            dolgu=R["kart"], dolgu_hover=R["kart_ic"], yazi_rengi=R["solgun"],
            kenar=R["cizgi"], kalin=False, punto=9)
        self.btn_token_yardim.pack(fill="x", pady=(10, 0))

    def _sohbet_karti(self, ana):
        self.kart_sohbet = Kart(ana, katlanabilir=True)
        self.kart_sohbet.pack(fill="x", pady=(0, 12))
        g = self.kart_sohbet.govde

        # kaynak secici: ozel sohbet / sunucu
        self.kaynak = "dm"
        self.kaynak_butonlari = {}
        secici = tk.Frame(g, bg=R["kart_ic"], highlightbackground=R["cizgi"],
                          highlightthickness=1)
        secici.pack(fill="x", pady=(0, 10))
        for kod in ("dm", "guild"):
            b = tk.Label(secici, bg=R["kart_ic"], fg=R["solgun"],
                         font=(YAZI, 9, "bold"), pady=7, cursor="hand2")
            b.pack(side="left", fill="x", expand=True)
            b.bind("<Button-1>", lambda _e, k=kod: self._kaynagi_degistir(k))
            self.kaynak_butonlari[kod] = b

        # --- ozel sohbet gorunumu ---
        self.cerceve_dm = tk.Frame(g, bg=R["kart"])
        self.lbl_dm = tk.Label(self.cerceve_dm, bg=R["kart"], fg=R["solgun"],
                               font=(YAZI, 9))
        self.lbl_dm.pack(anchor="w", pady=(0, 6))
        satir_dm = tk.Frame(self.cerceve_dm, bg=R["kart"])
        satir_dm.pack(fill="x")
        self.acilir = ttk.Combobox(satir_dm, state="readonly",
                                   style="Koyu.TCombobox", font=(YAZI, 10))
        self.acilir.pack(side="left", fill="x", expand=True)
        self.acilir.bind("<<ComboboxSelected>>", self._kanal_secildi)
        self.btn_yenile = Buton(satir_dm, "↻", komut=self.sohbetleri_yenile,
                                genislik=36, yukseklik=30, dolgu=R["kart_ic"],
                                dolgu_hover=R["kart_hover"], yazi_rengi=R["metin"],
                                kenar=R["cizgi"], punto=12)
        self.btn_yenile.pack(side="left", padx=(8, 0))

        # --- sunucu gorunumu ---
        self.cerceve_sunucu = tk.Frame(g, bg=R["kart"])
        self.lbl_sunucu = tk.Label(self.cerceve_sunucu, bg=R["kart"],
                                   fg=R["solgun"], font=(YAZI, 9))
        self.lbl_sunucu.pack(anchor="w", pady=(0, 6))
        satir_s = tk.Frame(self.cerceve_sunucu, bg=R["kart"])
        satir_s.pack(fill="x")
        self.acilir_sunucu = ttk.Combobox(satir_s, state="readonly",
                                          style="Koyu.TCombobox", font=(YAZI, 10))
        self.acilir_sunucu.pack(side="left", fill="x", expand=True)
        self.acilir_sunucu.bind("<<ComboboxSelected>>", self._sunucu_secildi)
        self.btn_sunucu_yenile = Buton(
            satir_s, "↻", komut=self.sunuculari_yenile, genislik=36,
            yukseklik=30, dolgu=R["kart_ic"], dolgu_hover=R["kart_hover"],
            yazi_rengi=R["metin"], kenar=R["cizgi"], punto=12)
        self.btn_sunucu_yenile.pack(side="left", padx=(8, 0))

        self.lbl_gkanal = tk.Label(self.cerceve_sunucu, bg=R["kart"],
                                   fg=R["solgun"], font=(YAZI, 9))
        self.lbl_gkanal.pack(anchor="w", pady=(10, 6))
        self.acilir_gkanal = ttk.Combobox(self.cerceve_sunucu, state="readonly",
                                          style="Koyu.TCombobox", font=(YAZI, 10))
        self.acilir_gkanal.pack(fill="x")
        self.acilir_gkanal.bind("<<ComboboxSelected>>", self._gkanal_secildi)

        self.cerceve_dm.pack(fill="x")

        self.lbl_kanal = tk.Label(g, bg=R["kart"], fg=R["solgun"], font=(YAZI, 9))
        self.lbl_kanal.pack(anchor="w", pady=(10, 5))
        self.gir_kanal = Giris(g, genislik=34)
        self.gir_kanal.pack(fill="x")

    def _ayarlar_karti(self, ana):
        self.kart_ayar = Kart(ana, katlanabilir=True)
        self.kart_ayar.pack(fill="x")
        g = self.kart_ayar.govde

        # deneme modu -> anahtar
        st = tk.Frame(g, bg=R["kart"])
        st.pack(fill="x")
        yazi = tk.Frame(st, bg=R["kart"])
        yazi.pack(side="left", fill="x", expand=True)
        self.lbl_deneme = tk.Label(yazi, bg=R["kart"], fg=R["metin"],
                                   font=(YAZI, 10, "bold"), anchor="w")
        self.lbl_deneme.pack(anchor="w")
        self.lbl_deneme_ipucu = tk.Label(yazi, bg=R["kart"], fg=R["solgun"],
                                         font=(YAZI, 8), anchor="w")
        self.lbl_deneme_ipucu.pack(anchor="w")
        self.anahtar_deneme = Anahtar(st, deger=True, komut=self._deneme_degisti)
        self.anahtar_deneme.pack(side="right", pady=4)

        tk.Frame(g, bg=R["cizgi"], height=1).pack(fill="x", pady=10)

        ikili = tk.Frame(g, bg=R["kart"])
        ikili.pack(fill="x")
        for sutun, (etiket_adi, ipucu_adi, varsayilan) in enumerate(
                [("lbl_gecikme", "lbl_gecikme_ipucu", "2.4"),
                 ("lbl_limit", "lbl_limit_ipucu", "0")]):
            hucre = tk.Frame(ikili, bg=R["kart"])
            hucre.grid(row=0, column=sutun, sticky="ew", padx=(0, 10) if sutun == 0 else (10, 0))
            ikili.columnconfigure(sutun, weight=1)
            # uzun cevirilerde tasmasin diye metinler sarmalanir
            baslik_satiri = tk.Frame(hucre, bg=R["kart"])
            baslik_satiri.pack(anchor="w", fill="x", pady=(0, 6))
            etiket = tk.Label(baslik_satiri, bg=R["kart"], fg=R["solgun"],
                              font=(YAZI, 9), wraplength=142, justify="left",
                              anchor="w")
            etiket.pack(side="left")
            if sutun == 0:  # yalnizca bekleme suresinin yaninda aciklama
                self.bilgi_gecikme = Bilgi(baslik_satiri, zemin=R["kart"])
                self.bilgi_gecikme.pack(side="left", padx=(6, 0))
            giris = Giris(hucre, genislik=6)
            giris.pack(fill="x")
            giris.set(varsayilan)
            ipucu = tk.Label(hucre, bg=R["kart"], fg=R["solgun"], font=(YAZI, 8),
                             wraplength=168, justify="left", anchor="w")
            ipucu.pack(anchor="w", fill="x", pady=(2, 0))
            setattr(self, etiket_adi, etiket)
            setattr(self, ipucu_adi, ipucu)
            setattr(self, "gir_gecikme" if sutun == 0 else "gir_limit", giris)

        self.lbl_filtre = tk.Label(g, bg=R["kart"], fg=R["solgun"], font=(YAZI, 9))
        self.lbl_filtre.pack(anchor="w", pady=(10, 5))
        self.gir_filtre = Giris(g, genislik=34)
        self.gir_filtre.pack(fill="x")
        self.lbl_filtre_ipucu = tk.Label(g, bg=R["kart"], fg=R["solgun"],
                                         font=(YAZI, 8))
        self.lbl_filtre_ipucu.pack(anchor="w", pady=(2, 0))

        # tarih araligi: ayrintilar ayri pencerede, burada tek satir ozet
        self.bas_tarih = None
        self.bit_tarih = None
        self.lbl_tarih = tk.Label(g, bg=R["kart"], fg=R["solgun"], font=(YAZI, 9))
        self.lbl_tarih.pack(anchor="w", pady=(14, 6))
        self.btn_tarih = Buton(g, "", komut=self._tarih_penceresi, genislik=368,
                               yukseklik=34, dolgu=R["kart_ic"],
                               dolgu_hover=R["kart_hover"], yazi_rengi=R["metin"],
                               kenar=R["cizgi"], kalin=False, punto=9)
        self.btn_tarih.pack(fill="x")

    def _istatistikler(self, ana):
        satir = tk.Frame(ana, bg=R["zemin"])
        satir.pack(fill="x")
        self.kutular = {}
        for sutun, (anahtar, renk) in enumerate(
                [("stat_scanned", R["metin"]), ("stat_deleted", R["olumlu"]),
                 ("stat_skipped", R["uyari"]), ("stat_failed", R["hata"])]):
            kutu = Istatistik(satir, "", renk)
            kutu.grid(row=0, column=sutun, sticky="ew",
                      padx=(0 if sutun == 0 else 6, 0 if sutun == 3 else 6))
            satir.columnconfigure(sutun, weight=1)
            self.kutular[anahtar] = kutu

    def _eylem_cubugu(self, ana):
        kutu = tk.Frame(ana, bg=R["kart"], highlightbackground=R["cizgi"],
                        highlightthickness=1)
        kutu.pack(fill="x", pady=12)
        ic = tk.Frame(kutu, bg=R["kart"])
        ic.pack(fill="x", padx=16, pady=14)

        self.btn_basla = Buton(ic, "", komut=self.basla, genislik=160, yukseklik=42)
        self.btn_basla.pack(side="left")
        self.btn_dur = Buton(ic, "", komut=self.dur, genislik=130, yukseklik=42,
                             dolgu=R["kart_ic"], dolgu_hover=R["kart_hover"],
                             yazi_rengi=R["metin"], kenar=R["cizgi"])
        self.btn_dur.pack(side="left", padx=10)
        self.btn_dur.durum(False)

        self.btn_test = Buton(ic, "", komut=self._test_penceresi, genislik=120,
                              yukseklik=42, dolgu=R["kart_ic"],
                              dolgu_hover=R["kart_hover"], yazi_rengi=R["metin"],
                              kenar=R["cizgi"], kalin=False)
        self.btn_test.pack(side="left")

        # ilerleme: yuvarlak uclu ince cubuk + yuzde/durum yazisi
        ilerleme_kutu = tk.Frame(ic, bg=R["kart"])
        ilerleme_kutu.pack(side="right")
        self.lbl_ilerleme = tk.Label(ilerleme_kutu, bg=R["kart"], fg=R["solgun"],
                                     font=(YAZI, 9), anchor="e")
        self.lbl_ilerleme.pack(anchor="e", pady=(0, 6))
        self.cubuk = Ilerleme(ilerleme_kutu, genislik=230, yukseklik=8)
        self.cubuk.pack(anchor="e")

    def _kayit_karti(self, ana):
        self.kart_kayit = Kart(ana)
        self.kart_kayit.pack(fill="both", expand=True, pady=(0, 0))
        g = self.kart_kayit.govde

        sarmal = tk.Frame(g, bg=R["kart_ic"], highlightbackground=R["cizgi"],
                          highlightthickness=1)
        sarmal.pack(fill="both", expand=True)
        self.kayit = tk.Text(sarmal, bg=R["kart_ic"], fg=R["metin"], bd=0,
                             relief="flat", wrap="none", font=(YAZI_TEK, 9),
                             state="disabled", padx=12, pady=10,
                             selectbackground=R["vurgu_sonuk"])
        kaydirma = ttk.Scrollbar(sarmal, command=self.kayit.yview)
        self.kayit.configure(yscrollcommand=kaydirma.set)
        kaydirma.pack(side="right", fill="y")
        self.kayit.pack(side="left", fill="both", expand=True)

        for etiket, renk in [("bilgi", R["solgun"]), ("olumlu", R["olumlu"]),
                             ("uyari", R["uyari"]), ("hata", R["hata"]),
                             ("baslik", R["metin"])]:
            self.kayit.tag_configure(etiket, foreground=renk)
        self.kayit.tag_configure("baslik", font=(YAZI_TEK, 9, "bold"))

        self.btn_temizle = Buton(g, "", komut=self._kaydi_temizle, genislik=100,
                                 yukseklik=32, dolgu=R["kart_ic"],
                                 dolgu_hover=R["kart_hover"], yazi_rengi=R["solgun"],
                                 kenar=R["cizgi"], kalin=False, punto=9)
        self.btn_temizle.pack(anchor="e", pady=(10, 0))

    def _alt_bar(self):
        bar = tk.Frame(self, bg=R["kart"], height=68)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        bar.columnconfigure(1, weight=1)

        # sol: bagis dugmeleri
        sol = tk.Frame(bar, bg=R["kart"])
        sol.grid(row=0, column=0, sticky="w", padx=(16, 0))
        self.btn_bagis = Buton(
            sol, "", komut=self._bagis_ac, genislik=196, yukseklik=44,
            dolgu=R["beyaz"], dolgu_hover="#F1F1F3", yazi_rengi="#111318",
            kenar=R["vurgu"], kenar_kalinlik=3, yaricap=22, punto=11,
            simge="♥", simge_rengi=R["vurgu"], simge_punto=15)
        self.btn_bagis.pack(side="left", pady=12)

        # orta: dipnot + soluk ingilizce satiri
        orta = tk.Frame(bar, bg=R["kart"])
        orta.grid(row=0, column=1)
        self.lbl_dipnot = tk.Label(orta, bg=R["kart"], fg=R["vurgu"],
                                   font=(YAZI, 9, "bold"))
        self.lbl_dipnot.pack()
        self.lbl_dipnot_alt = tk.Label(orta, bg=R["kart"], fg=DIPNOT_SOLUK,
                                       font=(YAZI, 8))
        self.lbl_dipnot_alt.pack()

        # sag: dipnot tam ortada kalsin diye sol taraftaki dugme kadar bosluk
        tk.Frame(bar, bg=R["kart"], width=148).grid(row=0, column=2, sticky="e")

    def _bagis_ac(self):
        """Nakit ve coin secenegini gosteren kucuk pencere."""
        t = self.cev.t
        pencere = tk.Toplevel(self)
        pencere.title(t("dlg_donate_t"))
        pencere.configure(bg=R["zemin"])
        pencere.resizable(False, False)
        pencere.transient(self)
        pencere_ikonu(pencere)

        ic = tk.Frame(pencere, bg=R["zemin"])
        ic.pack(fill="both", expand=True, padx=20, pady=18)

        tk.Label(ic, text=t("dlg_donate_t"), bg=R["zemin"], fg=R["metin"],
                 font=(YAZI, 14, "bold")).pack(anchor="w")
        tk.Label(ic, text=t("donate_intro"), bg=R["zemin"], fg=R["solgun"],
                 font=(YAZI, 9), wraplength=430, justify="left").pack(
                     anchor="w", pady=(4, 14))

        self._bagis_secenegi(
            ic, _nakit_simgesi, "#E0A63C", t("pay_cash_t"), t("pay_cash_d"),
            BAGIS_LINKI[8:], t("pay_cash_btn"),
            lambda: webbrowser.open(BAGIS_LINKI))

        self._bagis_secenegi(
            ic, _usdt_simgesi, "#26A17B", t("pay_coin_t"), t("pay_coin_d"),
            CUZDAN, t("pay_coin_btn"), None, kopyala=True)

        Buton(ic, t("btn_close"), komut=pencere.destroy, genislik=100,
              yukseklik=34, dolgu=R["kart_ic"], dolgu_hover=R["kart_hover"],
              yazi_rengi=R["metin"], kenar=R["cizgi"], kalin=False, punto=9,
              zemin=R["zemin"]).pack(anchor="e", pady=(14, 0))

        pencere.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - pencere.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - pencere.winfo_height()) // 3
        pencere.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        pencere.grab_set()

    def _bagis_secenegi(self, ana, cizim, simge_rengi, baslik, aciklama,
                        deger, dugme_metni, komut, kopyala=False):
        """Bagis penceresindeki tek bir odeme secenegi kutusu."""
        kart = tk.Frame(ana, bg=R["kart"], highlightbackground=R["cizgi"],
                        highlightthickness=1)
        kart.pack(fill="x", pady=(0, 10))
        govde = tk.Frame(kart, bg=R["kart"])
        govde.pack(fill="x", padx=14, pady=12)

        # yuvarlak simge rozeti; simge daire icinde tam ortalanir
        CAP = 44
        rozet = tk.Canvas(govde, width=CAP, height=CAP, bg=R["kart"],
                          highlightthickness=0)
        rozet.pack(side="left", padx=(0, 12))
        rozet.create_oval(1, 1, CAP - 1, CAP - 1, fill=simge_rengi, outline="")
        cizim(rozet, CAP / 2, CAP / 2, CAP)

        yazi = tk.Frame(govde, bg=R["kart"])
        yazi.pack(side="left", fill="x", expand=True)
        tk.Label(yazi, text=baslik, bg=R["kart"], fg=R["metin"],
                 font=(YAZI, 11, "bold")).pack(anchor="w")
        tk.Label(yazi, text=aciklama, bg=R["kart"], fg=R["solgun"],
                 font=(YAZI, 8), wraplength=300, justify="left").pack(anchor="w")
        self._secilebilir_metin(yazi, deger)

        dugme = Buton(govde, dugme_metni, genislik=132, yukseklik=36, punto=9)
        dugme.pack(side="right")
        if kopyala:
            def kopyalandi():
                self.clipboard_clear()
                self.clipboard_append(deger)
                dugme.metni_ayarla(self.cev.t("copied"))
                dugme.after(1600, lambda: dugme.metni_ayarla(dugme_metni))
            dugme.komut = kopyalandi
        else:
            dugme.komut = komut

    def _secilebilir_metin(self, ana, deger):
        """Fareyle secilip sag tik ile kopyalanabilen salt okunur metin."""
        t = self.cev.t
        kutu = tk.Entry(ana, bd=0, relief="flat", bg=R["kart"], fg=R["vurgu"],
                        font=(YAZI_TEK, 8), readonlybackground=R["kart"],
                        highlightthickness=0, cursor="xterm",
                        selectbackground=R["vurgu_sonuk"],
                        selectforeground=R["beyaz"], width=len(deger) + 2)
        kutu.insert(0, deger)
        kutu.configure(state="readonly")
        kutu.pack(anchor="w", pady=(4, 0))

        menu = tk.Menu(kutu, tearoff=0, bg=R["kart_ic"], fg=R["metin"],
                       activebackground=R["vurgu"], activeforeground=R["beyaz"],
                       bd=0, font=(YAZI, 9))

        def kopyala():
            self.clipboard_clear()
            self.clipboard_append(deger)

        def hepsini_sec():
            kutu.configure(state="normal")
            kutu.select_range(0, "end")
            kutu.focus_set()
            kutu.configure(state="readonly")

        menu.add_command(label=t("ctx_copy"), command=kopyala)
        menu.add_command(label=t("ctx_select_all"), command=hepsini_sec)
        kutu.bind("<Button-3>",
                  lambda o: menu.tk_popup(o.x_root, o.y_root))
        return kutu

    # ---------------- sistem testi ----------------
    def _test_penceresi(self):
        """Hicbir sey silmeden baglanti, izin ve kanal kontrolu yapar."""
        t = self.cev.t
        pencere = tk.Toplevel(self)
        pencere.title(t("test_title"))
        pencere.configure(bg=R["zemin"])
        pencere.resizable(False, False)
        pencere.transient(self)
        pencere_ikonu(pencere)

        ic = tk.Frame(pencere, bg=R["zemin"])
        ic.pack(fill="both", expand=True, padx=22, pady=18)
        tk.Label(ic, text=t("test_title"), bg=R["zemin"], fg=R["metin"],
                 font=(YAZI, 14, "bold")).pack(anchor="w")
        tk.Label(ic, text=t("test_intro"), bg=R["zemin"], fg=R["solgun"],
                 font=(YAZI, 9), wraplength=460, justify="left").pack(
                     anchor="w", pady=(4, 14))

        kontroller = ["test_c_token", "test_c_dm", "test_c_guild",
                      "test_c_channel", "test_c_mine", "test_c_rate"]
        satirlar = {}
        for anahtar in kontroller:
            kutu = tk.Frame(ic, bg=R["kart"], highlightbackground=R["cizgi"],
                            highlightthickness=1)
            kutu.pack(fill="x", pady=(0, 6))
            durum = tk.Label(kutu, text="•", bg=R["kart"], fg=R["solgun"],
                             font=(YAZI, 13, "bold"), width=2)
            durum.pack(side="left", padx=(12, 8), pady=10)
            yazi = tk.Frame(kutu, bg=R["kart"])
            yazi.pack(side="left", fill="x", expand=True, pady=8)
            tk.Label(yazi, text=t(anahtar), bg=R["kart"], fg=R["metin"],
                     font=(YAZI, 9, "bold")).pack(anchor="w")
            sonuc = tk.Label(yazi, text="—", bg=R["kart"], fg=R["solgun"],
                             font=(YAZI, 8), wraplength=380, justify="left")
            sonuc.pack(anchor="w")
            satirlar[anahtar] = (durum, sonuc)

        alt = tk.Frame(ic, bg=R["zemin"])
        alt.pack(fill="x", pady=(10, 0))
        btn_calistir = Buton(alt, t("test_run"), genislik=170, yukseklik=38,
                             punto=9, zemin=R["zemin"])
        btn_calistir.pack(side="right")
        Buton(alt, t("btn_close"), komut=pencere.destroy, genislik=100,
              yukseklik=38, dolgu=R["kart_ic"], dolgu_hover=R["kart_hover"],
              yazi_rengi=R["metin"], kenar=R["cizgi"], kalin=False, punto=9,
              zemin=R["zemin"]).pack(side="left")

        def isaretle(anahtar, tamam, aciklama):
            durum, sonuc = satirlar[anahtar]
            durum.configure(text="✓" if tamam else "✕",
                            fg=R["olumlu"] if tamam else R["hata"])
            sonuc.configure(text=aciklama,
                            fg=R["metin"] if tamam else R["hata"])

        def calistir():
            btn_calistir.durum(False)
            for durum, sonuc in satirlar.values():
                durum.configure(text="•", fg=R["solgun"])
                sonuc.configure(text=t("test_wait"), fg=R["solgun"])
            pencere.update_idletasks()

            if not self.api:
                for anahtar in kontroller:
                    isaretle(anahtar, False, t("dlg_need_connect_b"))
                btn_calistir.durum(True)
                return

            # 1) token
            try:
                ben = self.api.al("/users/@me")
                benim_id = ben["id"]
                isaretle("test_c_token", True,
                         t("test_r_token", name=ben.get("username"), id=benim_id))
            except ApiHatasi as e:
                for anahtar in kontroller:
                    isaretle(anahtar, False, str(e))
                btn_calistir.durum(True)
                return
            pencere.update_idletasks()

            # 2) ozel sohbetler
            try:
                dm = self.api.al("/users/@me/channels")
                isaretle("test_c_dm", True, t("test_r_dm", n=len(dm)))
            except ApiHatasi as e:
                isaretle("test_c_dm", False, str(e))
            pencere.update_idletasks()

            # 3) sunucular
            try:
                sunucu = self.api.al("/users/@me/guilds")
                isaretle("test_c_guild", True, t("test_r_guild", n=len(sunucu)))
            except ApiHatasi as e:
                isaretle("test_c_guild", False, str(e))
            pencere.update_idletasks()

            # 4-5) secili kanal ve icindeki kendi mesajlarin
            kanal_id = self.gir_kanal.get().strip()
            if not kanal_id.isdigit():
                isaretle("test_c_channel", False, t("test_none_channel"))
                isaretle("test_c_mine", False, t("test_none_channel"))
            else:
                try:
                    mesajlar = self.api.al(
                        f"/channels/{kanal_id}/messages?limit=100")
                    isaretle("test_c_channel", True,
                             t("test_r_channel", n=len(mesajlar)))
                    benim = sum(1 for m in mesajlar
                                if m["author"]["id"] == benim_id
                                and m.get("type", 0) in SILINEBILIR_TIPLER)
                    if benim:
                        isaretle("test_c_mine", True,
                                 t("test_r_mine", n=benim, scanned=len(mesajlar)))
                    else:
                        isaretle("test_c_mine", False,
                                 t("test_r_mine_zero", scanned=len(mesajlar)))
                except ApiHatasi as e:
                    isaretle("test_c_channel", False, str(e))
                    isaretle("test_c_mine", False, str(e))
            pencere.update_idletasks()

            # 6) bekleme suresi guvenli mi
            try:
                gecikme = float(self.gir_gecikme.get().replace(",", "."))
            except ValueError:
                gecikme = 0.0
            guvenli = gecikme >= 2.4
            isaretle("test_c_rate", guvenli,
                     t("test_r_rate", sec=gecikme,
                       level=t("test_rate_good") if guvenli
                       else t("test_rate_risky")))

            self.yaz(t("test_done"), "bilgi")
            btn_calistir.metni_ayarla(t("test_again"))
            btn_calistir.durum(True)

        btn_calistir.komut = calistir

        pencere.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - pencere.winfo_width()) // 2
        y = self.winfo_rooty() + max(
            (self.winfo_height() - pencere.winfo_height()) // 4, 10)
        pencere.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        pencere.grab_set()

    # ---------------- token rehberi ----------------
    def _token_rehberi_ac(self):
        """Token'in nasil alinacagini adim adim anlatan pencere."""
        t = self.cev.t
        pencere = tk.Toplevel(self)
        pencere.title(t("tok_title"))
        pencere.configure(bg=R["zemin"])
        pencere.transient(self)
        pencere_ikonu(pencere)

        ic = tk.Frame(pencere, bg=R["zemin"])
        ic.pack(fill="both", expand=True, padx=20, pady=18)

        tk.Label(ic, text=t("tok_title"), bg=R["zemin"], fg=R["metin"],
                 font=(YAZI, 14, "bold")).pack(anchor="w")
        tk.Label(ic, text=t("tok_intro"), bg=R["zemin"], fg=R["solgun"],
                 font=(YAZI, 9), wraplength=520, justify="left").pack(
                     anchor="w", pady=(5, 12))

        # kaydirilabilir metin: diller uzunluk olarak cok degisiyor
        sarmal = tk.Frame(ic, bg=R["kart_ic"], highlightbackground=R["cizgi"],
                          highlightthickness=1)
        sarmal.pack(fill="both", expand=True)
        metin = tk.Text(sarmal, bg=R["kart_ic"], fg=R["metin"], bd=0,
                        relief="flat", wrap="word", font=(YAZI, 10),
                        padx=14, pady=12, height=17, width=58,
                        cursor="arrow", selectbackground=R["vurgu_sonuk"])
        kaydirma = ttk.Scrollbar(sarmal, command=metin.yview)
        metin.configure(yscrollcommand=kaydirma.set)
        kaydirma.pack(side="right", fill="y")
        metin.pack(side="left", fill="both", expand=True)

        metin.tag_configure("baslik", foreground=R["vurgu"],
                            font=(YAZI, 10, "bold"), spacing1=10, spacing3=6)
        metin.tag_configure("adim", lmargin1=6, lmargin2=26, spacing3=7)
        metin.tag_configure("numara", foreground=R["vurgu"],
                            font=(YAZI, 10, "bold"))
        metin.tag_configure("ipucu", foreground=R["solgun"], spacing1=8,
                            spacing3=4, lmargin1=6, lmargin2=6)

        def bolum(baslik_anahtari, adim_anahtarlari):
            metin.insert("end", t(baslik_anahtari) + "\n", "baslik")
            for sira, anahtar in enumerate(adim_anahtarlari, 1):
                metin.insert("end", f"{sira}. ", ("adim", "numara"))
                metin.insert("end", t(anahtar) + "\n", "adim")

        bolum("tok_m1_t", ["tok_m1_1", "tok_m1_2", "tok_m1_3",
                           "tok_m1_4", "tok_m1_5"])
        bolum("tok_m2_t", ["tok_m2_1", "tok_m2_2", "tok_m2_3"])
        metin.insert("end", t("tok_check_t") + "\n", "baslik")
        metin.insert("end", t("tok_check") + "\n", "ipucu")
        metin.configure(state="disabled")

        # guvenlik uyarisi
        uyari = tk.Frame(ic, bg="#2A1D12", highlightbackground="#4A3520",
                         highlightthickness=1)
        uyari.pack(fill="x", pady=(12, 0))
        tk.Label(uyari, text="⚠", bg="#2A1D12", fg=R["uyari"],
                 font=(YAZI, 12)).pack(side="left", padx=(12, 8), pady=10)
        tk.Label(uyari, text=t("tok_warn"), bg="#2A1D12", fg="#D9A566",
                 font=(YAZI, 8), wraplength=470, justify="left").pack(
                     side="left", pady=10, padx=(0, 12))

        Buton(ic, t("btn_close"), komut=pencere.destroy, genislik=100,
              yukseklik=34, dolgu=R["kart_ic"], dolgu_hover=R["kart_hover"],
              yazi_rengi=R["metin"], kenar=R["cizgi"], kalin=False, punto=9,
              zemin=R["zemin"]).pack(anchor="e", pady=(12, 0))

        pencere.update_idletasks()
        pencere.resizable(False, False)
        x = self.winfo_rootx() + (self.winfo_width() - pencere.winfo_width()) // 2
        y = self.winfo_rooty() + max(
            (self.winfo_height() - pencere.winfo_height()) // 3, 10)
        pencere.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        pencere.grab_set()

    # ---------------- dil ----------------
    def _dili_degistir(self, kod):
        self.cev.ayarla(kod)
        self._dilleri_uygula()

    def _dilleri_uygula(self):
        t = self.cev.t
        self.title(t("app_title"))
        self.lbl_baslik.configure(text=t("app_title"))
        self.lbl_uyari.configure(text=t("warn_banner"))
        self.lbl_dipnot.configure(text=t("footer_note"))
        self.lbl_dipnot_alt.configure(text=self.cev.alt_metin("footer_note"))

        for kod, dugme in self.dil_butonlari.items():
            secili = kod == self.cev.dil
            dugme.configure(fg=R["beyaz"] if secili else R["solgun"],
                            bg=R["vurgu"] if secili else R["kart_ic"])

        self.kart_hesap.basligi_ayarla(t("sec_account"))
        self.kart_sohbet.basligi_ayarla(t("sec_chat"))
        self.kart_ayar.basligi_ayarla(t("sec_options"))
        self.kart_kayit.basligi_ayarla(t("sec_log"))

        self.lbl_token.configure(text=t("lbl_token"))
        self.gir_token.ipucunu_degistir(t("ph_token"))
        self.btn_goster.metni_ayarla(
            t("btn_hide") if not self._token_gizli() else t("btn_show"))
        self.btn_baglan.metni_ayarla(t("btn_connect"))

        self.kaynak_butonlari["dm"].configure(text=t("src_dm"))
        self.kaynak_butonlari["guild"].configure(text=t("src_guild"))
        self._kaynagi_degistir(self.kaynak)
        self.lbl_dm.configure(text=t("lbl_dm"))
        self.lbl_sunucu.configure(text=t("lbl_guild"))
        self.lbl_gkanal.configure(text=t("lbl_gchannel"))
        if not self.sunucular:
            self.acilir_sunucu.set(t("ph_guild"))
        if not self.gkanallar:
            self.acilir_gkanal.set(t("ph_gchannel"))
        if not self.kanallar:
            self.acilir.set(t("ph_dm"))
        self.lbl_kanal.configure(text=t("lbl_channel_id"))
        self.gir_kanal.ipucunu_degistir(t("ph_channel"))

        self.lbl_deneme.configure(text=t("opt_dry"))
        self.lbl_deneme_ipucu.configure(text=t("hint_dry"))
        self.lbl_gecikme.configure(text=t("opt_delay"))
        self.lbl_gecikme_ipucu.configure(text=t("hint_delay"))
        self.bilgi_gecikme.metni_ayarla(t("delay_info"))
        self.lbl_limit.configure(text=t("opt_max"))
        self.lbl_limit_ipucu.configure(text=t("hint_max"))
        self.lbl_filtre.configure(text=t("opt_contains"))
        self.gir_filtre.ipucunu_degistir(t("ph_contains"))
        self.lbl_filtre_ipucu.configure(text=t("hint_contains"))
        self.lbl_tarih.configure(text=t("opt_date"))
        self.btn_tarih.metni_ayarla(self._tarih_ozeti())

        self.btn_basla.metni_ayarla(t("btn_start"))
        self.btn_dur.metni_ayarla(t("btn_stop"))
        self.btn_temizle.metni_ayarla(t("btn_clear"))
        self.btn_test.metni_ayarla(t("btn_test"))
        if not (self.isci and self.isci.is_alive()):
            self.lbl_ilerleme.configure(text=t("prog_idle"))
        self.btn_bagis.metni_ayarla(buyuk_harf(t("btn_donate"), self.cev.dil))
        self.btn_token_yardim.metni_ayarla(f"?  {t('btn_how_token')}")

        for anahtar, kutu in self.kutular.items():
            kutu.etiketi_ayarla(t(anahtar))

        self.lbl_durum.configure(
            text=t("st_connected") if self.api else t("st_disconnected"))

    # ---------------- kucuk yardimcilar ----------------
    def _token_gizli(self):
        return self.gir_token.gizli_mi()

    def _token_gizle_goster(self):
        gizli = self._token_gizli()
        self.gir_token.gizliligi_ayarla(not gizli)
        self.btn_goster.metni_ayarla(
            self.cev.t("btn_show") if not gizli else self.cev.t("btn_hide"))

    def _deneme_degisti(self, deger):
        self.btn_basla.dolgu = R["vurgu"] if not deger else R["olumlu"]
        self.btn_basla.dolgu_hover = R["vurgu_hover"] if not deger else "#48C46E"
        self.btn_basla._cik()

    def _kaydi_temizle(self):
        self.kayit.configure(state="normal")
        self.kayit.delete("1.0", "end")
        self.kayit.configure(state="disabled")

    def yaz(self, metin, etiket="bilgi"):
        self.kayit.configure(state="normal")
        self.kayit.insert("end", metin + "\n", etiket)
        self.kayit.see("end")
        self.kayit.configure(state="disabled")

    def _durumu_ayarla(self, metin, renk):
        self.lbl_durum.configure(text=metin, fg=renk)
        self.durum_nokta.itemconfig(self._nokta, fill=renk)

    # ---------------- eylemler ----------------
    def baglan(self):
        t = self.cev.t
        token = self.gir_token.get().strip().strip('"')
        if not token:
            messagebox.showerror(t("dlg_missing_token_t"), t("dlg_missing_token_b"))
            return

        self._durumu_ayarla(t("st_connecting"), R["uyari"])
        self.update_idletasks()

        api = Api(token, self.cev)
        try:
            ben = api.al("/users/@me")
        except ApiHatasi as e:
            self.api = None
            self._durumu_ayarla(t("st_disconnected"), R["hata"])
            messagebox.showerror(t("dlg_conn_err_t"), str(e))
            return

        self.api = api
        self._durumu_ayarla(f"{t('st_connected')} · {ben.get('username')}", R["olumlu"])
        self.yaz(t("log_connected", name=ben.get("username")), "olumlu")
        self.sohbetleri_yenile()

    def sohbetleri_yenile(self):
        """Ozel sohbet listesini mevcut token ile yeniden ceker."""
        t = self.cev.t
        if not self.api:
            messagebox.showerror(t("dlg_need_connect_t"), t("dlg_need_connect_b"))
            return

        onceki_id = self.gir_kanal.get().strip()
        self.btn_yenile.metni_ayarla("…")
        self.update_idletasks()
        try:
            ozeller = self.api.al("/users/@me/channels")
        except ApiHatasi as e:
            messagebox.showerror(t("dlg_conn_err_t"), str(e))
            return
        finally:
            self.btn_yenile.metni_ayarla("↻")

        self.kanallar = []
        for kanal in ozeller:
            adlar = ", ".join(k.get("username", "?")
                              for k in kanal.get("recipients", []))
            etiket = adlar or kanal.get("name") or "Grup"
            self.kanallar.append((f"{etiket}  ·  {kanal['id']}", kanal["id"]))
        self.kanallar.sort(key=lambda x: x[0].lower())
        self.acilir["values"] = [k[0] for k in self.kanallar]

        if self.kanallar:
            # yenilemeden once secili olan sohbet hala varsa uzerinde kal
            sira = next((i for i, (_e, kid) in enumerate(self.kanallar)
                         if kid == onceki_id), 0)
            self.acilir.current(sira)
            self.gir_kanal.set(self.kanallar[sira][1])
        self.yaz(t("log_dms", n=len(self.kanallar)), "bilgi")

    def _kanal_secildi(self, _olay=None):
        sira = self.acilir.current()
        if sira >= 0:
            self.gir_kanal.set(self.kanallar[sira][1])

    # ---------------- sunucu kanallari ----------------
    def _kaynagi_degistir(self, kod):
        self.kaynak = kod
        self.cerceve_dm.pack_forget()
        self.cerceve_sunucu.pack_forget()
        (self.cerceve_dm if kod == "dm" else self.cerceve_sunucu).pack(
            fill="x", before=self.lbl_kanal)
        for k, dugme in self.kaynak_butonlari.items():
            secili = k == kod
            dugme.configure(fg=R["beyaz"] if secili else R["solgun"],
                            bg=R["vurgu"] if secili else R["kart_ic"])
        if kod == "guild" and not self.sunucular and self.api:
            self.sunuculari_yenile()

    def sunuculari_yenile(self):
        """Uye olunan sunucularin listesini ceker."""
        t = self.cev.t
        if not self.api:
            messagebox.showerror(t("dlg_need_connect_t"), t("dlg_need_connect_b"))
            return
        self.btn_sunucu_yenile.metni_ayarla("…")
        self.update_idletasks()
        try:
            sunucular = self.api.al("/users/@me/guilds")
        except ApiHatasi as e:
            messagebox.showerror(t("dlg_conn_err_t"), str(e))
            return
        finally:
            self.btn_sunucu_yenile.metni_ayarla("↻")

        self.sunucular = sorted(
            [(s.get("name", "?"), s["id"]) for s in sunucular],
            key=lambda x: x[0].lower())
        self.acilir_sunucu["values"] = [a for a, _ in self.sunucular]
        self.acilir_gkanal["values"] = []
        self.acilir_gkanal.set(t("ph_gchannel"))
        self.yaz(t("log_guilds", n=len(self.sunucular)), "bilgi")
        if self.sunucular:
            self.acilir_sunucu.current(0)
            self._sunucu_secildi()

    def _sunucu_secildi(self, _olay=None):
        """Secilen sunucunun yazi kanallarini ceker."""
        t = self.cev.t
        sira = self.acilir_sunucu.current()
        if sira < 0 or not self.api:
            return
        sunucu_id = self.sunucular[sira][1]
        self.acilir_gkanal.set(t("test_wait"))
        self.update_idletasks()
        try:
            kanallar = self.api.al(f"/guilds/{sunucu_id}/channels")
        except ApiHatasi as e:
            self.acilir_gkanal.set(t("ph_gchannel"))
            messagebox.showerror(t("dlg_conn_err_t"), str(e))
            return

        # 0: yazi kanali, 5: duyuru kanali — digerlerinde mesaj silinmez
        kategoriler = {k["id"]: k.get("name", "") for k in kanallar
                       if k.get("type") == 4}
        self.gkanallar = []
        for k in kanallar:
            if k.get("type") not in (0, 5):
                continue
            kategori = kategoriler.get(k.get("parent_id"))
            ad = f"#{k.get('name', '?')}"
            self.gkanallar.append(
                (f"{kategori} / {ad}" if kategori else ad, k["id"],
                 k.get("position", 0)))
        self.gkanallar.sort(key=lambda x: (x[0].lower(), x[2]))
        self.acilir_gkanal["values"] = [a for a, _i, _p in self.gkanallar]
        self.yaz(t("log_gchannels", n=len(self.gkanallar)), "bilgi")
        if self.gkanallar:
            self.acilir_gkanal.current(0)
            self.gir_kanal.set(self.gkanallar[0][1])
        else:
            self.acilir_gkanal.set(t("ph_gchannel"))

    def _gkanal_secildi(self, _olay=None):
        sira = self.acilir_gkanal.current()
        if sira >= 0:
            self.gir_kanal.set(self.gkanallar[sira][1])

    # ---------------- tarih araligi ----------------
    def _tarih_ozeti(self):
        t = self.cev.t
        if not self.bas_tarih and not self.bit_tarih:
            return t("date_all")
        bas = self.bas_tarih.strftime("%d.%m.%Y") if self.bas_tarih else t("date_none")
        bit = self.bit_tarih.strftime("%d.%m.%Y") if self.bit_tarih else t("date_none")
        return f"{bas}  →  {bit}"

    def _tarih_penceresi(self):
        t = self.cev.t
        pencere = tk.Toplevel(self)
        pencere.title(t("date_title"))
        pencere.configure(bg=R["zemin"])
        pencere.resizable(False, False)
        pencere.transient(self)
        pencere_ikonu(pencere)

        ic = tk.Frame(pencere, bg=R["zemin"])
        ic.pack(fill="both", expand=True, padx=22, pady=18)
        tk.Label(ic, text=t("date_title"), bg=R["zemin"], fg=R["metin"],
                 font=(YAZI, 14, "bold")).pack(anchor="w")
        tk.Label(ic, text=t("date_intro"), bg=R["zemin"], fg=R["solgun"],
                 font=(YAZI, 9), wraplength=420, justify="left").pack(
                     anchor="w", pady=(4, 16))

        seciciler = {}
        for anahtar, mevcut in (("date_from", self.bas_tarih),
                                ("date_to", self.bit_tarih)):
            kutu = tk.Frame(ic, bg=R["kart"], highlightbackground=R["cizgi"],
                            highlightthickness=1)
            kutu.pack(fill="x", pady=(0, 10))
            tk.Label(kutu, text=t(anahtar), bg=R["kart"], fg=R["metin"],
                     font=(YAZI, 10, "bold")).pack(anchor="w", padx=14, pady=(10, 6))
            sec = TarihSecici(kutu, self.cev, zemin=R["kart"])
            sec.pack(anchor="w", padx=14, pady=(0, 12))
            sec.ayarla(mevcut)
            seciciler[anahtar] = sec

        def uygula():
            bas = seciciler["date_from"].tarih()
            bit = seciciler["date_to"].tarih()
            if bas and bit and bas > bit:
                messagebox.showerror(t("date_invalid_t"), t("date_invalid_b"),
                                     parent=pencere)
                return
            self.bas_tarih = bas
            self.bit_tarih = bit
            self.btn_tarih.metni_ayarla(self._tarih_ozeti())
            pencere.destroy()

        def temizle():
            for sec in seciciler.values():
                sec.ayarla(None)

        dugmeler = tk.Frame(ic, bg=R["zemin"])
        dugmeler.pack(fill="x", pady=(8, 0))
        Buton(dugmeler, t("date_clear"), komut=temizle, genislik=110,
              yukseklik=36, dolgu=R["kart_ic"], dolgu_hover=R["kart_hover"],
              yazi_rengi=R["solgun"], kenar=R["cizgi"], kalin=False, punto=9,
              zemin=R["zemin"]).pack(side="left")
        Buton(dugmeler, t("date_apply"), komut=uygula, genislik=150,
              yukseklik=36, punto=9, zemin=R["zemin"]).pack(side="right")

        pencere.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - pencere.winfo_width()) // 2
        y = self.winfo_rooty() + max(
            (self.winfo_height() - pencere.winfo_height()) // 3, 10)
        pencere.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        pencere.grab_set()

    def basla(self):
        t = self.cev.t
        if not self.api:
            messagebox.showerror(t("dlg_need_connect_t"), t("dlg_need_connect_b"))
            return
        kanal_id = self.gir_kanal.get().strip()
        if not kanal_id.isdigit():
            messagebox.showerror(t("dlg_bad_channel_t"), t("dlg_bad_channel_b"))
            return
        try:
            gecikme = max(0.3, float(self.gir_gecikme.get().replace(",", ".")))
            limit = int(self.gir_limit.get() or 0)
        except ValueError:
            messagebox.showerror(t("dlg_bad_option_t"), t("dlg_bad_option_b"))
            return

        deneme = self.anahtar_deneme.get()
        if not deneme and not messagebox.askyesno(
                t("dlg_confirm_t"), t("dlg_confirm_b", ch=kanal_id), icon="warning"):
            return

        for kutu in self.kutular.values():
            kutu.ayarla(0)
        self.durdur = threading.Event()
        ayarlar = {"deneme": deneme, "gecikme": gecikme, "limit": limit,
                   "filtre": self.gir_filtre.get(),
                   "bas_tarih": (datetime.datetime.combine(
                       self.bas_tarih, datetime.time.min)
                       if self.bas_tarih else None),
                   "bit_tarih": (datetime.datetime.combine(
                       self.bit_tarih, datetime.time.max)
                       if self.bit_tarih else None)}
        self.isci = Isci(self.api, kanal_id, ayarlar, self.kuyruk,
                         self.durdur, self.cev)
        self.isci.start()

        self.btn_basla.durum(False)
        self.btn_dur.durum(True)
        self._animasyonu_baslat()

    def dur(self):
        self.durdur.set()
        self.yaz(self.cev.t("log_stopping"), "uyari")

    # ---------------- ilerleme ----------------
    def _animasyonu_baslat(self, adim=0):
        """Toplam bilinmiyorsa kayan parca, biliniyorsa sabit oran gosterilir."""
        if self.durdur.is_set() and not (self.isci and self.isci.is_alive()):
            return
        if self._oran is None:
            bas = (adim % 60) / 60.0 - 0.25
            self.cubuk.ayarla(bas + 0.25, max(bas, 0.0))
            self.lbl_ilerleme.configure(text=self.cev.t("prog_running"))
        else:
            self.cubuk.ayarla(self._oran)
            self.lbl_ilerleme.configure(text=f"%{int(self._oran * 100)}")
        self._animasyon = self.after(28, self._animasyonu_baslat, adim + 1)

    def _ilerlemeyi_hesapla(self, silindi, limit, gonderim, bas_tarih):
        """Bilinen bir hedef varsa 0-1 arasi oran uretir, yoksa None."""
        if limit:
            self._oran = min(silindi / limit, 1.0)
        elif bas_tarih and gonderim:
            # simdiden baslangic tarihine dogru ne kadar ilerledik
            simdi = datetime.datetime.now()
            toplam = (simdi - bas_tarih).total_seconds()
            kalan = (gonderim - bas_tarih).total_seconds()
            self._oran = (min(max(1 - kalan / toplam, 0.0), 1.0)
                          if toplam > 0 else None)
        else:
            self._oran = None

    def _animasyonu_durdur(self):
        if self._animasyon:
            self.after_cancel(self._animasyon)
            self._animasyon = None
        self._oran = None
        self.cubuk.ayarla(0)
        self.lbl_ilerleme.configure(text=self.cev.t("prog_idle"))

    # ---------------- kuyruk ----------------
    def _kuyrugu_isle(self):
        try:
            while True:
                tur, yuk = self.kuyruk.get_nowait()
                if tur == "kayit":
                    self.yaz(*yuk)
                elif tur == "sayac":
                    for anahtar, deger in zip(
                            ["stat_scanned", "stat_deleted", "stat_skipped",
                             "stat_failed"], yuk):
                        self.kutular[anahtar].ayarla(deger)
                elif tur == "ilerleme":
                    self._ilerlemeyi_hesapla(*yuk)
                elif tur == "bitti":
                    self.btn_basla.durum(True)
                    self.btn_dur.durum(False)
                    self._animasyonu_durdur()
        except queue.Empty:
            pass
        self.after(120, self._kuyrugu_isle)

    def _kapat(self):
        self.durdur.set()
        self.destroy()


if __name__ == "__main__":
    from tema import gorev_cubugu_kimligi
    gorev_cubugu_kimligi()  # gorev cubugunda kendi ikonumuz ciksin

    dil = "tr"
    try:
        from splash import acilis_ekrani_goster
        dil = acilis_ekrani_goster() or "tr"
    except Exception:
        pass  # acilis ekrani sorun cikarirsa uygulama yine de acilsin

    # Sorumluluk reddi kabul edilmeden uygulama acilmaz
    from onay import onay_al
    if not onay_al(dil):
        raise SystemExit(0)

    Uygulama(dil).mainloop()
