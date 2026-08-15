"""Sorumluluk reddi ve kullanim rehberi ekrani.

Iki asamalidir: once sorumluluk metni (sonuna kadar okunmadan onaylanamaz),
sonra kisa kullanim rehberi. Kullanici kabul etmezse uygulama acilmaz.
"""

import tkinter as tk

from i18n import Ceviri
from tema import R, YAZI, Anahtar, Buton, pencere_ikonu

G, Y = 720, 660

DISC_PARAGRAFLAR = ["disc_p1", "disc_p2", "disc_p3", "disc_p4",
                    "disc_p5", "disc_p6", "disc_p7", "disc_p8"]
HOWTO_ADIMLAR = ["howto_1", "howto_2", "howto_3", "howto_4", "howto_5"]


class OnayEkrani:
    def __init__(self, dil="tr"):
        self.cev = Ceviri(dil)
        self.kabul_edildi = False
        self._sona_gelindi = False

        self.kok = tk.Tk()
        self.kok.title(self.cev.t("disc_title"))
        self.kok.configure(bg=R["zemin"])
        self.kok.resizable(False, False)
        pencere_ikonu(self.kok)

        ek_g, ek_y = self.kok.winfo_screenwidth(), self.kok.winfo_screenheight()
        y = min(Y, ek_y - 120)
        self.kok.geometry(f"{G}x{y}+{max((ek_g - G) // 2, 0)}+"
                          f"{max((ek_y - 90 - y) // 2, 0)}")
        self.kok.protocol("WM_DELETE_WINDOW", self._reddet)

        self.govde = tk.Frame(self.kok, bg=R["zemin"])
        self.govde.pack(fill="both", expand=True)
        self._sorumluluk_sayfasi()

    # ---------------- 1. sayfa: sorumluluk reddi ----------------
    def _sorumluluk_sayfasi(self):
        t = self.cev.t

        # en ustte sabit uyari seridi
        serit = tk.Frame(self.kok, bg=R["vurgu"])
        serit.pack(fill="x", side="top", before=self.govde)
        tk.Label(serit, text="⚠  " + t("disc_banner"), bg=R["vurgu"],
                 fg=R["beyaz"], font=(YAZI, 11, "bold"), wraplength=G - 40,
                 justify="center", pady=12).pack(fill="x")
        self._serit = serit

        ic = tk.Frame(self.govde, bg=R["zemin"])
        ic.pack(fill="both", expand=True, padx=22, pady=18)

        tk.Label(ic, text=t("disc_title"), bg=R["zemin"], fg=R["metin"],
                 font=(YAZI, 15, "bold")).pack(anchor="w")
        tk.Label(ic, text=t("disc_scroll"), bg=R["zemin"], fg=R["solgun"],
                 font=(YAZI, 9)).pack(anchor="w", pady=(4, 12))

        sarmal = tk.Frame(ic, bg=R["kart_ic"], highlightbackground=R["cizgi"],
                          highlightthickness=1)
        sarmal.pack(fill="both", expand=True)
        self.metin = tk.Text(sarmal, bg=R["kart_ic"], fg=R["metin"], bd=0,
                             relief="flat", wrap="word", font=(YAZI, 10),
                             padx=16, pady=14, cursor="arrow", height=13,
                             selectbackground=R["vurgu_sonuk"])
        kaydirma = tk.Scrollbar(sarmal, command=self._kaydir,
                                bg=R["kart_ic"], troughcolor=R["kart"],
                                bd=0, highlightthickness=0,
                                activebackground=R["vurgu"])
        self.metin.configure(yscrollcommand=self._kaydirma_degisti)
        self._kaydirma = kaydirma
        kaydirma.pack(side="right", fill="y")
        self.metin.pack(side="left", fill="both", expand=True)

        self.metin.tag_configure("madde", spacing1=6, spacing3=10,
                                 lmargin1=4, lmargin2=22)
        self.metin.tag_configure("numara", foreground=R["vurgu"],
                                 font=(YAZI, 10, "bold"))
        for sira, anahtar in enumerate(DISC_PARAGRAFLAR, 1):
            self.metin.insert("end", f"{sira}. ", ("madde", "numara"))
            self.metin.insert("end", t(anahtar) + "\n", "madde")
        self.metin.configure(state="disabled")
        self.metin.bind("<MouseWheel>", self._tekerlek)

        # onay kutusu (metin sonuna kadar okunmadan aktiflesmez)
        onay_satiri = tk.Frame(ic, bg=R["zemin"])
        onay_satiri.pack(fill="x", pady=(14, 0))
        self.anahtar = Anahtar(onay_satiri, deger=False, komut=self._onay_degisti,
                               zemin=R["zemin"])
        self.anahtar.pack(side="left")
        self.anahtar.configure(cursor="arrow")
        self.anahtar.unbind("<Button-1>")  # okunana kadar kapali
        self.lbl_onay = tk.Label(onay_satiri, text=t("disc_check"),
                                 bg=R["zemin"], fg=R["solgun"], font=(YAZI, 9),
                                 wraplength=G - 130, justify="left")
        self.lbl_onay.pack(side="left", padx=(12, 0))

        dugmeler = tk.Frame(ic, bg=R["zemin"])
        dugmeler.pack(fill="x", pady=(16, 0))
        Buton(dugmeler, t("disc_decline"), komut=self._reddet, genislik=150,
              yukseklik=40, dolgu=R["kart_ic"], dolgu_hover=R["kart_hover"],
              yazi_rengi=R["solgun"], kenar=R["cizgi"], kalin=False,
              zemin=R["zemin"]).pack(side="left")
        self.btn_kabul = Buton(dugmeler, t("disc_accept"), komut=self._kabul_et,
                               genislik=190, yukseklik=40, zemin=R["zemin"])
        self.btn_kabul.pack(side="right")
        self.btn_kabul.durum(False)

        self.kok.after(120, self._sonu_kontrol)

    # --- kaydirma takibi ---
    def _kaydir(self, *args):
        self.metin.yview(*args)
        self._sonu_kontrol()

    def _kaydirma_degisti(self, ilk, son):
        self._kaydirma.set(ilk, son)
        self._sonu_kontrol()

    def _tekerlek(self, olay):
        self.metin.yview_scroll(int(-olay.delta / 120), "units")
        self._sonu_kontrol()
        return "break"

    def _sonu_kontrol(self):
        """Metnin sonuna gelindiyse onay kutusunu acar."""
        if self._sona_gelindi:
            return
        try:
            son = self.metin.yview()[1]
        except tk.TclError:
            return
        if son >= 0.999:  # metin kisa olsa da (tek ekrana sigsa da) acilir
            self._sona_gelindi = True
            self.anahtar.configure(cursor="hand2")
            self.anahtar.bind("<Button-1>", self.anahtar.degistir)
            self.lbl_onay.configure(fg=R["metin"])

    def _onay_degisti(self, deger):
        self.btn_kabul.durum(bool(deger))

    # ---------------- 2. sayfa: nasil kullanilir ----------------
    def _kabul_et(self):
        if not (self._sona_gelindi and self.anahtar.get()):
            return
        t = self.cev.t
        self._serit.destroy()
        for cocuk in self.govde.winfo_children():
            cocuk.destroy()
        self.kok.title(t("howto_title"))

        ic = tk.Frame(self.govde, bg=R["zemin"])
        ic.pack(fill="both", expand=True, padx=22, pady=22)

        tk.Label(ic, text=t("howto_title"), bg=R["zemin"], fg=R["metin"],
                 font=(YAZI, 15, "bold")).pack(anchor="w")
        tk.Label(ic, text=t("howto_intro"), bg=R["zemin"], fg=R["solgun"],
                 font=(YAZI, 9), wraplength=G - 60, justify="left").pack(
                     anchor="w", pady=(4, 16))

        for sira, anahtar in enumerate(HOWTO_ADIMLAR, 1):
            satir = tk.Frame(ic, bg=R["kart"], highlightbackground=R["cizgi"],
                             highlightthickness=1)
            satir.pack(fill="x", pady=(0, 8))
            rozet = tk.Canvas(satir, width=30, height=30, bg=R["kart"],
                              highlightthickness=0)
            rozet.pack(side="left", padx=(12, 10), pady=12)
            rozet.create_oval(2, 2, 28, 28, fill=R["vurgu"], outline="")
            rozet.create_text(15, 16, text=str(sira), fill=R["beyaz"],
                              font=(YAZI, 11, "bold"))
            tk.Label(satir, text=t(anahtar), bg=R["kart"], fg=R["metin"],
                     font=(YAZI, 9), wraplength=G - 130, justify="left").pack(
                         side="left", pady=12, padx=(0, 12))

        uyari = tk.Frame(ic, bg="#2A1D12", highlightbackground="#4A3520",
                         highlightthickness=1)
        uyari.pack(fill="x", pady=(6, 0))
        tk.Label(uyari, text="⚠", bg="#2A1D12", fg=R["uyari"],
                 font=(YAZI, 12)).pack(side="left", padx=(12, 8), pady=10)
        tk.Label(uyari, text=t("howto_note"), bg="#2A1D12", fg="#D9A566",
                 font=(YAZI, 9), wraplength=G - 120, justify="left").pack(
                     side="left", pady=10, padx=(0, 12))

        Buton(ic, t("howto_start"), komut=self._basla, genislik=200,
              yukseklik=42, zemin=R["zemin"]).pack(anchor="e", pady=(18, 0))

        # Rehber sayfasi sorumluluk metninden kisa; pencereyi icerige gore kis
        self.kok.update_idletasks()
        self.kok.geometry(f"{G}x{self.govde.winfo_reqheight()}")

    def _basla(self):
        self.kabul_edildi = True
        self.kok.destroy()

    def _reddet(self):
        self.kabul_edildi = False
        self.kok.destroy()

    def calistir(self):
        self.kok.mainloop()
        return self.kabul_edildi


def onay_al(dil="tr"):
    """Sorumluluk ekranini gosterir; kullanici kabul ettiyse True doner."""
    return OnayEkrani(dil).calistir()


if __name__ == "__main__":
    import sys
    print(onay_al(sys.argv[1] if len(sys.argv) > 1 else "tr"))
