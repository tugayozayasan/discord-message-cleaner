"""Acilis ekrani: once dil secimi, sonra yukleme, sonra uygulama."""

import tkinter as tk

from i18n import DILLER, Ceviri
from tema import R, YAZI, Buton, Ilerleme, kaynak_yolu, pencere_ikonu

KIRMIZI = "#E30A17"
KIRMIZI_HOVER = "#F5333F"
SOLUK_BEYAZ = "#FFD9DC"
SOLUK_KIRMIZI = "#F0888F"   # dipnotun ingilizce satiri icin soluk ton

SLOGAN = "Ne mutlu Türküm diyene!"   # Atatürk, Onuncu Yıl Nutku (1933)
INGILIZCE_ALT = "EVERYONE SHALL RESPECT!"

G, Y = 780, 510
YUKLEME_MS = 2200


class AcilisEkrani:
    def __init__(self):
        self.secilen_dil = "tr"
        self.cev = Ceviri("tr")
        self._gorseller = []  # Tk gorselleri cop toplayiciya yem olmasin

        self.kok = tk.Tk()
        self.kok.overrideredirect(True)
        self.kok.configure(bg=KIRMIZI)
        ex, ey = self.kok.winfo_screenwidth(), self.kok.winfo_screenheight()
        self.kok.geometry(f"{G}x{Y}+{(ex - G) // 2}+{max((ey - Y) // 3, 0)}")
        try:
            self.kok.attributes("-topmost", True)
            self.kok.attributes("-alpha", 0.0)
        except tk.TclError:
            pass

        pencere_ikonu(self.kok)

        self.tuval = tk.Canvas(self.kok, width=G, height=Y, bg=KIRMIZI,
                               highlightthickness=0, bd=0)
        self.tuval.pack(fill="both", expand=True)
        self._zemini_ciz()

        # Icerik alani: once dil secimi, sonra yukleme
        self.icerik = tk.Frame(self.tuval, bg=KIRMIZI)
        self.tuval.create_window(310, 236, window=self.icerik, anchor="nw",
                                 width=440, height=190)
        self._dil_secimi_kur()

        self.kok.bind("<Escape>", lambda _: self._bitir())
        self._belirginlestir()

    # ---------- sabit gorsel ogeler ----------
    def _zemini_ciz(self):
        # Bayrak once cizilir; canvas cizim sirasi = katman sirasi, yani en altta
        # kalir ve portre/yazilar uzerine biner.
        bayrak = self._gorsel_yukle("bayrak_kose.png")
        if bayrak:
            self.tuval.create_image(8, 8, image=bayrak, anchor="nw")

        self.tuval.create_rectangle(7, 7, G - 7, Y - 7, outline="#FFFFFF", width=2)

        portre = self._gorsel_yukle("ataturk_beyaz.png")
        if portre:
            self.tuval.create_image(152, 212, image=portre)
        imza = self._gorsel_yukle("imza_beyaz.png")
        if imza:
            self.tuval.create_image(152, 361, image=imza)

        # Slogan kisaldigi icin punto buyutuldu, alan bos kalmasin
        self.tuval.create_text(310, 126, text=SLOGAN, fill="#FFFFFF",
                               font=(YAZI, 25, "bold"), anchor="w")
        self.tuval.create_text(312, 168, text=INGILIZCE_ALT, fill=SOLUK_BEYAZ,
                               font=(YAZI, 12, "normal"), anchor="w")
        self.tuval.create_line(310, 200, G - 40, 200, fill="#F07A82", width=1)

        self.dipnot = self.tuval.create_text(
            G // 2, Y - 42, text=self.cev.t("footer_note"), fill=SOLUK_BEYAZ,
            font=(YAZI, 9, "bold"), anchor="center", width=G - 80,
            justify="center")
        # ayni not, daha soluk ve kucuk puntoyla ingilizce
        self.dipnot_alt = self.tuval.create_text(
            G // 2, Y - 24, text=self.cev.alt_metin("footer_note"),
            fill=SOLUK_KIRMIZI, font=(YAZI, 8), anchor="center", width=G - 80,
            justify="center")

    def _gorsel_yukle(self, ad):
        yol = kaynak_yolu(ad)
        if not yol:
            return None
        try:
            gorsel = tk.PhotoImage(file=yol)
        except tk.TclError:
            return None
        self._gorseller.append(gorsel)
        return gorsel

    # ---------- 1. asama: dil secimi ----------
    def _dil_secimi_kur(self):
        tk.Label(self.icerik, text="Dil seçin  ·  Choose your language",
                 bg=KIRMIZI, fg="#FFFFFF", font=(YAZI, 11, "bold")).pack(anchor="w")

        izgara = tk.Frame(self.icerik, bg=KIRMIZI)
        izgara.pack(anchor="w", pady=(16, 0))

        for sira, (kod, ad) in enumerate(DILLER):
            btn = Buton(izgara, ad, komut=lambda k=kod: self._dil_secildi(k),
                        genislik=205, yukseklik=46, dolgu=KIRMIZI,
                        dolgu_hover=KIRMIZI_HOVER, yazi_rengi="#FFFFFF",
                        kenar="#FFFFFF", zemin=KIRMIZI, yaricap=12, punto=11)
            btn.grid(row=sira // 2, column=sira % 2, padx=(0, 16), pady=(0, 14))

    def _dil_secildi(self, kod):
        self.secilen_dil = kod
        self.cev.ayarla(kod)
        self.tuval.itemconfig(self.dipnot, text=self.cev.t("footer_note"))
        self.tuval.itemconfig(self.dipnot_alt,
                              text=self.cev.alt_metin("footer_note"))
        for cocuk in self.icerik.winfo_children():
            cocuk.destroy()
        self._yukleme_kur()

    # ---------- 2. asama: yukleme ----------
    def _yukleme_kur(self):
        tk.Label(self.icerik, text=self.cev.t("loading"), bg=KIRMIZI,
                 fg="#FFFFFF", font=(YAZI, 12, "bold")).pack(anchor="w", pady=(38, 0))

        self.cubuk = Ilerleme(self.icerik, genislik=420, yukseklik=7,
                              zemin=KIRMIZI, ray="#B00812", renk="#FFFFFF")
        self.cubuk.pack(anchor="w", pady=(14, 0))

        self.yuzde = tk.Label(self.icerik, text="0%", bg=KIRMIZI, fg=SOLUK_BEYAZ,
                              font=(YAZI, 10))
        self.yuzde.pack(anchor="w", pady=(8, 0))

        self._say(0, max(YUKLEME_MS // 20, 1))

    def _say(self, adim, toplam):
        if not self.kok.winfo_exists():
            return
        oran = adim / toplam
        self.cubuk.ayarla(oran)
        self.yuzde.configure(text=f"{int(oran * 100)}%")
        if adim < toplam:
            self.kok.after(20, self._say, adim + 1, toplam)
        else:
            self.kok.after(220, self._bitir)

    # ---------- ortak ----------
    def _belirginlestir(self, deger=0.0):
        if not self.kok.winfo_exists():
            return
        try:
            self.kok.attributes("-alpha", min(deger, 1.0))
        except tk.TclError:
            return
        if deger < 1.0:
            self.kok.after(16, self._belirginlestir, deger + 0.09)

    def _bitir(self):
        if self.kok.winfo_exists():
            self.kok.destroy()

    def calistir(self):
        self.kok.mainloop()
        return self.secilen_dil


def acilis_ekrani_goster():
    """Acilis ekranini gosterir ve secilen dil kodunu dondurur."""
    return AcilisEkrani().calistir()


if __name__ == "__main__":
    print(acilis_ekrani_goster())
