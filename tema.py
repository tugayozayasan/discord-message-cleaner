"""Koyu tema paleti ve tkinter icin modern widget'lar."""

import os
import sys
import tkinter as tk
from tkinter import ttk


def kaynak_yolu(ad):
    """Varligi hem .py hem de paketlenmis .exe icin bulur."""
    adaylar = []
    if hasattr(sys, "_MEIPASS"):  # onefile exe'nin gecici klasoru
        adaylar += [os.path.join(sys._MEIPASS, "assets", ad),
                    os.path.join(sys._MEIPASS, ad)]
    kok = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
           else os.path.dirname(os.path.abspath(__file__)))
    adaylar += [os.path.join(kok, "assets", ad), os.path.join(kok, ad)]
    for yol in adaylar:
        if os.path.exists(yol):
            return yol
    return None


def gorev_cubugu_kimligi(kimlik="Klevian.DiscordMesajTemizleyici"):
    """Windows gorev cubugunda kendi ikonumuzun cikmasini saglar.

    Bu yapilmazsa Windows uygulamayi Python'un altinda gruplar ve gorev
    cubugunda varsayilan Python/Tk ikonu gorunur.
    """
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(kimlik)
    except Exception:
        pass  # Windows disi ya da desteklenmiyorsa onemli degil


def pencere_ikonu(pencere):
    """Pencereye uygulama ikonunu uygular (basarisiz olursa sessizce gecer)."""
    ico = kaynak_yolu("appicon.ico")
    if ico:
        try:
            pencere.iconbitmap(ico)
            return
        except tk.TclError:
            pass
    png = kaynak_yolu("appicon.png")
    if png:
        try:
            gorsel = tk.PhotoImage(file=png)
            pencere.iconphoto(True, gorsel)
            pencere._ikon_ref = gorsel  # cop toplayiciya yem olmasin
        except tk.TclError:
            pass

R = {
    "zemin":        "#0E1013",
    "kart":         "#171A20",
    "kart_ic":      "#1E222A",
    "kart_hover":   "#242935",
    "cizgi":        "#282D38",
    "metin":        "#EAECEF",
    "solgun":       "#8B93A1",
    "vurgu":        "#E30A17",
    "vurgu_hover":  "#FF2231",
    "vurgu_sonuk":  "#7A1017",
    "olumlu":       "#3BA55D",
    "uyari":        "#F0A020",
    "hata":         "#ED4245",
    "beyaz":        "#FFFFFF",
}

YAZI = "Segoe UI"
YAZI_TEK = "Consolas"


def yuvarlak_dikdortgen(tuval, x1, y1, x2, y2, r, **kw):
    """Canvas uzerine yuvarlak koseli dikdortgen cizer."""
    r = min(r, abs(x2 - x1) / 2, abs(y2 - y1) / 2)
    noktalar = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return tuval.create_polygon(noktalar, smooth=True, **kw)


class Buton(tk.Canvas):
    """Yuvarlak koseli, hover'a tepki veren duz buton."""

    def __init__(self, ana, metin, komut=None, genislik=120, yukseklik=38,
                 dolgu=None, dolgu_hover=None, yazi_rengi=None,
                 kenar=None, kalin=True, zemin=None, yaricap=10, punto=10,
                 kenar_kalinlik=1, simge=None, simge_rengi=None, simge_punto=None):
        zemin = zemin or R["kart"]
        super().__init__(ana, width=genislik, height=yukseklik, bg=zemin,
                         highlightthickness=0, bd=0)
        self.komut = komut
        self.dolgu = dolgu or R["vurgu"]
        self.dolgu_hover = dolgu_hover or R["vurgu_hover"]
        self.yazi_rengi = yazi_rengi or R["beyaz"]
        self.kenar = kenar
        self.aktif = True
        self._g, self._y, self._yaricap = genislik, yukseklik, yaricap

        pay = kenar_kalinlik / 2 + 0.5
        self._sekil = yuvarlak_dikdortgen(
            self, pay, pay, genislik - pay, yukseklik - pay, yaricap,
            fill=self.dolgu, outline=self.kenar or self.dolgu,
            width=kenar_kalinlik if self.kenar else 0)
        self._yazi = self.create_text(
            genislik / 2, yukseklik / 2, text=metin, fill=self.yazi_rengi,
            font=(YAZI, punto, "bold" if kalin else "normal"))

        # Metnin sagina, kendi rengiyle kucuk bir simge (orn. kalp)
        self._simge = None
        if simge:
            self._simge = self.create_text(
                0, yukseklik / 2, text=simge, fill=simge_rengi or self.yazi_rengi,
                font=(YAZI, simge_punto or punto, "bold"))
            self._yerlestir()

        self.bind("<Enter>", self._gir)
        self.bind("<Leave>", self._cik)
        self.bind("<Button-1>", self._tikla)
        self.configure(cursor="hand2")

    def _yerlestir(self):
        """Metin + simge ikilisini birlikte ortalar."""
        if not self._simge:
            return
        ARA = 10
        yazi_kutu = self.bbox(self._yazi)
        simge_kutu = self.bbox(self._simge)
        if not yazi_kutu or not simge_kutu:
            return
        yazi_g = yazi_kutu[2] - yazi_kutu[0]
        simge_g = simge_kutu[2] - simge_kutu[0]
        toplam = yazi_g + ARA + simge_g
        sol = (self._g - toplam) / 2
        self.coords(self._yazi, sol + yazi_g / 2, self._y / 2)
        self.coords(self._simge, sol + yazi_g + ARA + simge_g / 2, self._y / 2)

    def _gir(self, _=None):
        if self.aktif:
            self.itemconfig(self._sekil, fill=self.dolgu_hover)

    def _cik(self, _=None):
        if self.aktif:
            self.itemconfig(self._sekil, fill=self.dolgu)

    def _tikla(self, _=None):
        if self.aktif and self.komut:
            self.komut()

    def metni_ayarla(self, metin):
        self.itemconfig(self._yazi, text=metin)
        self._yerlestir()

    def durum(self, aktif):
        self.aktif = aktif
        self.itemconfig(self._sekil,
                        fill=self.dolgu if aktif else R["kart_ic"])
        self.itemconfig(self._yazi,
                        fill=self.yazi_rengi if aktif else R["solgun"])
        self.configure(cursor="hand2" if aktif else "arrow")


class Anahtar(tk.Canvas):
    """Modern ac/kapa dugmesi (checkbox yerine)."""

    G, Y = 48, 26

    def __init__(self, ana, deger=False, komut=None, zemin=None):
        zemin = zemin or R["kart"]
        super().__init__(ana, width=self.G, height=self.Y, bg=zemin,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.deger = bool(deger)
        self.komut = komut
        self._ray = yuvarlak_dikdortgen(self, 1, 3, self.G - 1, self.Y - 3,
                                        (self.Y - 6) / 2, fill="", outline="")
        self._topuz = self.create_oval(0, 0, 0, 0, fill=R["beyaz"], outline="")
        self._ciz()
        self.bind("<Button-1>", self.degistir)

    def _ciz(self):
        self.itemconfig(self._ray,
                        fill=R["vurgu"] if self.deger else R["cizgi"])
        rr = (self.Y - 10) / 2
        cx = (self.G - 12) if self.deger else 12
        self.coords(self._topuz, cx - rr, self.Y / 2 - rr, cx + rr, self.Y / 2 + rr)

    def degistir(self, _=None):
        self.deger = not self.deger
        self._ciz()
        if self.komut:
            self.komut(self.deger)

    def get(self):
        return self.deger

    def set(self, deger):
        self.deger = bool(deger)
        self._ciz()


class Giris(tk.Frame):
    """Odaklaninca kenari vurgulanan, ipucu metni destekleyen giris kutusu."""

    def __init__(self, ana, ipucu="", gizli=False, genislik=30, zemin=None):
        zemin = zemin or R["kart"]
        super().__init__(ana, bg=R["cizgi"], padx=1, pady=1)
        self._ipucu = ipucu
        self._ipucu_aktif = False
        # Maskeleme durumunun tek kaynagi burasi. Widget'tan okunursa ipucu
        # gosterilirken show="" oldugu icin maskeleme sessizce kayboluyor.
        self._gercek_show = "*" if gizli else ""

        self.giris = tk.Entry(
            self, bd=0, relief="flat", bg=R["kart_ic"], fg=R["metin"],
            insertbackground=R["vurgu"], font=(YAZI, 10), width=genislik,
            show="*" if gizli else "", disabledbackground=R["kart_ic"])
        self.giris.pack(fill="both", expand=True, ipady=7, ipadx=8)

        self.giris.bind("<FocusIn>", self._odak_geldi)
        self.giris.bind("<FocusOut>", self._odak_gitti)
        self._ipucu_goster()

    # --- ipucu metni ---
    def _ipucu_goster(self):
        if not self._ipucu or self.giris.get():
            return
        self._ipucu_aktif = True
        self.giris.configure(show="", fg=R["solgun"])
        self.giris.insert(0, self._ipucu)

    def _ipucu_gizle(self):
        if self._ipucu_aktif:
            self._ipucu_aktif = False
            self.giris.delete(0, "end")
            self.giris.configure(show=self._gercek_show, fg=R["metin"])

    def _odak_geldi(self, _=None):
        self.configure(bg=R["vurgu"])
        self._ipucu_gizle()

    def _odak_gitti(self, _=None):
        self.configure(bg=R["cizgi"])
        self._ipucu_goster()

    # --- deger ---
    def get(self):
        return "" if self._ipucu_aktif else self.giris.get()

    def set(self, deger):
        self._ipucu_aktif = False
        self.giris.configure(fg=R["metin"], show=self._gercek_show)
        self.giris.delete(0, "end")
        self.giris.insert(0, deger)

    def ipucunu_degistir(self, yeni):
        """Kutu bossa (ya da eski ipucunu gosteriyorsa) yeni ipucunu yazar."""
        bostu = self._ipucu_aktif or not self.giris.get()
        if self._ipucu_aktif:
            self.giris.delete(0, "end")
        self._ipucu = yeni
        self._ipucu_aktif = False
        if bostu:
            self._ipucu_goster()

    def gizli_mi(self):
        """Ipucu gosterilirken bile gercek maskeleme durumunu verir."""
        return self._gercek_show == "*"

    def gizliligi_ayarla(self, gizli):
        yeni = "*" if gizli else ""
        self._gercek_show = yeni
        if not self._ipucu_aktif:
            self.giris.configure(show=yeni)


class Bilgi(tk.Canvas):
    """Uzerine gelince aciklama balonu gosteren (i) simgesi."""

    def __init__(self, ana, metin="", zemin=None, cap=16):
        zemin = zemin or R["kart"]
        super().__init__(ana, width=cap + 2, height=cap + 2, bg=zemin,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.metin = metin
        self._balon = None
        self.create_oval(1, 1, cap, cap, fill=R["cizgi"], outline="")
        self.create_text((cap + 1) / 2, (cap + 1) / 2, text="i", fill=R["metin"],
                         font=(YAZI, 9, "bold"))
        self.bind("<Enter>", self._goster)
        self.bind("<Leave>", self._gizle)

    def metni_ayarla(self, metin):
        self.metin = metin

    def _goster(self, _=None):
        if self._balon or not self.metin:
            return
        self._balon = tk.Toplevel(self)
        self._balon.wm_overrideredirect(True)
        self._balon.configure(bg=R["cizgi"])
        cerceve = tk.Frame(self._balon, bg=R["kart_ic"])
        cerceve.pack(padx=1, pady=1)
        tk.Label(cerceve, text=self.metin, bg=R["kart_ic"], fg=R["metin"],
                 font=(YAZI, 8), wraplength=260, justify="left",
                 padx=10, pady=8).pack()
        self._balon.update_idletasks()
        x = self.winfo_rootx() + self.winfo_width() + 8
        y = self.winfo_rooty() - self._balon.winfo_height() // 2 + 8
        # ekranin sagindan tasiyorsa sola al
        if x + self._balon.winfo_width() > self.winfo_screenwidth():
            x = self.winfo_rootx() - self._balon.winfo_width() - 8
        self._balon.wm_geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _gizle(self, _=None):
        if self._balon:
            self._balon.destroy()
            self._balon = None


class Kart(tk.Frame):
    """Baslikli, kenarlikli icerik kutusu; istege bagli acilir-kapanir."""

    def __init__(self, ana, baslik="", rozet=None, katlanabilir=False, acik=True):
        super().__init__(ana, bg=R["kart"], highlightbackground=R["cizgi"],
                         highlightthickness=1, bd=0)
        self.katlanabilir = katlanabilir
        self.acik = acik

        self._ust = tk.Frame(self, bg=R["kart"])
        self._ust.pack(fill="x", padx=16, pady=(12, 0))

        cizgi = tk.Frame(self._ust, bg=R["vurgu"], width=3, height=14)
        cizgi.pack(side="left", pady=2)
        self.baslik = tk.Label(self._ust, text=baslik, bg=R["kart"],
                               fg=R["metin"], font=(YAZI, 11, "bold"))
        self.baslik.pack(side="left", padx=(8, 0))

        self._ok = None
        if katlanabilir:
            self._ok = tk.Label(self._ust, text="⌄", bg=R["kart"], fg=R["solgun"],
                                font=(YAZI, 11, "bold"))
            self._ok.pack(side="right")
            for w in (self._ust, cizgi, self.baslik, self._ok):
                w.configure(cursor="hand2")
                w.bind("<Button-1>", self.katla)
            self._ust.bind("<Enter>", lambda _e: self._vurgula(True))
            self._ust.bind("<Leave>", lambda _e: self._vurgula(False))

        if rozet is not None:
            self.rozet = tk.Label(self._ust, text=rozet, bg=R["kart"],
                                  fg=R["solgun"], font=(YAZI, 9))
            self.rozet.pack(side="right", padx=(0, 10))

        self.govde = tk.Frame(self, bg=R["kart"])
        self._govdeyi_yerlestir()

    def _vurgula(self, uzerinde):
        if self._ok:
            self._ok.configure(fg=R["metin"] if uzerinde else R["solgun"])

    def _govdeyi_yerlestir(self):
        if self.acik:
            self.govde.pack(fill="both", expand=True, padx=16, pady=(8, 12))
            self._ust.pack_configure(pady=(12, 0))
        else:
            self.govde.pack_forget()
            self._ust.pack_configure(pady=(12, 12))  # kapaliyken alt bosluk
        if self._ok:
            self._ok.configure(text="⌄" if self.acik else "›")

    def katla(self, _olay=None):
        if not self.katlanabilir:
            return
        self.acik = not self.acik
        self._govdeyi_yerlestir()

    def basligi_ayarla(self, metin):
        self.baslik.configure(text=metin)


class KaydirilabilirCerceve(tk.Frame):
    """Icerigi tasarsa dikey kaydirilabilen cerceve.

    Sol sutuna kart eklendikce pencere yuksekligi yetmiyordu; bu sarmalayici
    kucuk ekranlarda da her seye erisilmesini saglar.
    """

    def __init__(self, ana, genislik=400):
        super().__init__(ana, bg=R["zemin"])
        self.tuval = tk.Canvas(self, bg=R["zemin"], highlightthickness=0, bd=0,
                               width=genislik)
        self.cubuk = tk.Scrollbar(self, orient="vertical", command=self.tuval.yview,
                                  bg=R["kart"], troughcolor=R["zemin"], bd=0,
                                  highlightthickness=0, width=10,
                                  activebackground=R["vurgu"])
        self.tuval.configure(yscrollcommand=self._cubugu_guncelle)
        self.tuval.pack(side="left", fill="both", expand=True)

        self.ic = tk.Frame(self.tuval, bg=R["zemin"])
        self._pencere = self.tuval.create_window((0, 0), window=self.ic,
                                                 anchor="nw", width=genislik)
        self.ic.bind("<Configure>", self._icerik_degisti)
        self.bind_all("<MouseWheel>", self._tekerlek, add="+")

    def _icerik_degisti(self, _=None):
        self.tuval.configure(scrollregion=self.tuval.bbox("all"))
        self._cubuk_gerekli_mi()

    def _cubugu_guncelle(self, ilk, son):
        self.cubuk.set(ilk, son)
        self._cubuk_gerekli_mi()

    def _cubuk_gerekli_mi(self):
        """Kaydirma cubugunu yalnizca icerik tastiginda goster."""
        gerekli = self.ic.winfo_reqheight() > self.tuval.winfo_height()
        if gerekli and not self.cubuk.winfo_ismapped():
            self.cubuk.pack(side="right", fill="y")
        elif not gerekli and self.cubuk.winfo_ismapped():
            self.cubuk.pack_forget()

    def _tekerlek(self, olay):
        # yalnizca imlec bu cercevenin uzerindeyken kaydir
        w = self.winfo_containing(olay.x_root, olay.y_root)
        while w is not None:
            if w is self:
                self.tuval.yview_scroll(int(-olay.delta / 120), "units")
                return
            w = getattr(w, "master", None)


class TarihSecici(tk.Frame):
    """Gun / ay / yil acilir listelerinden olusan basit tarih secici."""

    def __init__(self, ana, cev, zemin=None):
        zemin = zemin or R["zemin"]
        super().__init__(ana, bg=zemin)
        self.cev = cev
        import datetime
        bu_yil = datetime.date.today().year

        # Her acilir liste kendi hucresinin icinde olusturulur; baska bir
        # cerceveye in_ ile paketlemek widget'i arkada birakiyor.
        kutular = {}
        for anahtar, genislik, degerler in (
                ("date_day", 5, [f"{g:02d}" for g in range(1, 32)]),
                ("date_month", 5, [f"{a:02d}" for a in range(1, 13)]),
                ("date_year", 7, [str(y) for y in range(bu_yil, 2014, -1)])):
            hucre = tk.Frame(self, bg=zemin)
            hucre.pack(side="left", padx=(0, 10))
            tk.Label(hucre, text=cev.t(anahtar), bg=zemin, fg=R["solgun"],
                     font=(YAZI, 8)).pack(anchor="w", pady=(0, 3))
            kutu = ttk.Combobox(hucre, state="readonly", width=genislik,
                                style="Koyu.TCombobox", font=(YAZI, 10),
                                values=[""] + degerler)
            kutu.pack()
            kutu.set("")
            kutular[anahtar] = kutu

        self.gun = kutular["date_day"]
        self.ay = kutular["date_month"]
        self.yil = kutular["date_year"]

    def tarih(self):
        """Secilen tarihi datetime.date olarak verir; eksikse None."""
        import datetime
        try:
            g, a, y = int(self.gun.get()), int(self.ay.get()), int(self.yil.get())
            return datetime.date(y, a, g)
        except ValueError:
            return None

    def ayarla(self, tarih):
        if tarih is None:
            self.gun.set(""), self.ay.set(""), self.yil.set("")
        else:
            self.gun.set(f"{tarih.day:02d}")
            self.ay.set(f"{tarih.month:02d}")
            self.yil.set(str(tarih.year))


class Istatistik(tk.Frame):
    """Buyuk sayi + kucuk etiket gosteren kutucuk."""

    def __init__(self, ana, etiket, renk=None):
        super().__init__(ana, bg=R["kart_ic"], highlightbackground=R["cizgi"],
                         highlightthickness=1, bd=0)
        self.sayi = tk.Label(self, text="0", bg=R["kart_ic"],
                             fg=renk or R["metin"], font=(YAZI, 20, "bold"))
        self.sayi.pack(pady=(10, 0))
        self.etiket = tk.Label(self, text=etiket, bg=R["kart_ic"], fg=R["solgun"],
                               font=(YAZI, 9))
        self.etiket.pack(pady=(0, 10))

    def ayarla(self, deger):
        self.sayi.configure(text=str(deger))

    def etiketi_ayarla(self, metin):
        self.etiket.configure(text=metin)


class Ilerleme(tk.Canvas):
    """Ince ilerleme cubugu."""

    def __init__(self, ana, genislik=300, yukseklik=6, zemin=None,
                 ray=None, renk=None):
        zemin = zemin or R["kart"]
        super().__init__(ana, width=genislik, height=yukseklik, bg=zemin,
                         highlightthickness=0, bd=0)
        self._g, self._y = genislik, yukseklik
        yuvarlak_dikdortgen(self, 0, 0, genislik, yukseklik, yukseklik / 2,
                            fill=ray or R["cizgi"], outline="")
        self._renk = renk or R["vurgu"]
        self._dolu = None

    def ayarla(self, oran, bas=0.0):
        """bas..oran arasini doldurur; bas>0 ise kayan parca cizer."""
        bas = max(0.0, min(1.0, bas))
        oran = max(0.0, min(1.0, oran))
        if self._dolu:
            self.delete(self._dolu)
            self._dolu = None
        if oran - bas > 0.01:
            self._dolu = yuvarlak_dikdortgen(
                self, self._g * bas, 0, self._g * oran, self._y, self._y / 2,
                fill=self._renk, outline="")
