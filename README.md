<div align="center">

<img src="screenshots/01-splash-dil-secimi.png" width="700" alt="Açılış ekranı ve dil seçimi">

# Discord Mesaj Temizleyici

**Seçtiğin sohbette sadece kendi attığın mesajları siler.**
Türkçe · English · Español · Deutsch

</div>

---

> [!WARNING]
> **Discord, kullanıcı hesaplarının API ile otomatize edilmesini (self-bot) Hizmet
> Şartları'nda yasaklar.** Kendi mesajlarını siliyor olsan bile hesabın askıya
> alınabilir. Bu program eğitim ve kişisel kullanım amaçlıdır; kullanım tamamen
> kendi sorumluluğundadır.

## Neden?

Discord'da bir sohbetteki eski mesajlarını toplu silmenin bir yolu yok — tek tek,
elle silmen gerekiyor. Yüzlerce mesaj varsa bu saatler sürer. Bu program o işi
senin yerine, kontrollü bir şekilde yapar.

## Öne çıkanlar

| | |
|---|---|
| 🛡️ **Deneme modu varsayılan açık** | İlk çalıştırmada hiçbir şey silinmez, sadece ne silineceği listelenir |
| 👤 **Sadece senin mesajların** | Karşı tarafın mesajlarına dokunmaz, silinemez sistem mesajlarını atlar |
| 🐢 **Hız sınırına saygılı** | Silmeler arası bekleme + 429 yanıtında otomatik bekleyip tekrar deneme |
| 🌍 **4 dil** | Açılışta seçilir, uygulama içinden anında değiştirilebilir |
| 🔒 **Diske hiçbir şey yazmaz** | Token yalnızca bellekte tutulur, program kapanınca gider |
| 🎯 **Filtreler** | Maksimum silme sayısı ve metin filtresi |
| ⏹️ **Her an durdurulabilir** | Durdur butonu işlemi temiz keser |

## Ekran görüntüleri

<div align="center">

**Açılış — dil seçimi**

<img src="screenshots/01-splash-dil-secimi.png" width="680">

**Ana pencere**

<img src="screenshots/02-uygulama-tr.png" width="680">

**English**

<img src="screenshots/03-uygulama-en.png" width="680">

<table>
<tr>
<td width="50%"><b>Token rehberi</b><br><img src="screenshots/04-token-rehberi.png"></td>
<td width="50%"><b>Bağış</b><br><img src="screenshots/05-bagis.png"></td>
</tr>
</table>

</div>

## Kurulum

### Hazır sürüm (önerilen)

[Releases](../../releases) sayfasından `DiscordMesajTemizleyici.exe` dosyasını indir
ve çift tıkla. Kurulum gerekmez, Python gerekmez.

> Windows SmartScreen uyarı verirse: dosya imzalı olmadığı için normaldir.
> **Daha fazla bilgi → Yine de çalıştır**.

### Kaynaktan çalıştırma

```bash
git clone https://github.com/KULLANICI_ADIN/discord-mesaj-temizleyici.git
cd discord-mesaj-temizleyici
python cleaner.py
```

Python 3.10+ yeterli. **Hiçbir harici bağımlılık yok** — sadece standart
kütüphane (`tkinter`, `urllib`) kullanılıyor.

### Kendi exe'ni derleme

```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name DiscordMesajTemizleyici --icon "assets/appicon.ico" --add-data "assets;assets" cleaner.py
```

## Kullanım

1. **Token'ı al.** Uygulamadaki **? Token nasıl alınır?** butonu adım adım anlatır.
2. **Bağlan.** Sağ üstteki rozet yeşile döner, özel sohbetlerin listelenir.
   Liste eskiyse yanındaki **↻** ile yenileyebilirsin.
3. **Sohbeti seç.** Listeden seç ya da sunucu kanalı için **Kanal ID** yapıştır
   (Discord → Ayarlar → Gelişmiş → Geliştirici Modu açıkken kanala sağ tık →
   *Kimliği Kopyala*).
4. **Önce deneme modunda çalıştır.** Hiçbir şey silinmez; kayıt penceresinde
   nelerin silineceğini görürsün.
5. Liste doğruysa deneme modunu kapat, **Başlat** → onayla.

### Ayarlar

| Ayar | Anlamı |
|---|---|
| **Bekleme (sn)** | Silmeler arası duraklama. Varsayılan `1.2`, en az `0.3`. Düşürmek hız sınırı ve ban riskini artırır. |
| **Maksimum silme** | `0` = sınırsız. İlk denemede `10`–`20` öneririm. |
| **Metin filtresi** | Boş = tüm mesajlar. Doluysa sadece o metni içeren mesajlar silinir. |

## Güvenlik ve gizlilik

- Token **diske yazılmaz**, yalnızca bellekte tutulur ve program kapanınca gider.
- Program yalnızca Discord'un kendi API'sine bağlanır; başka hiçbir yere veri göndermez.
- Token'ın hesabının tam anahtarıdır: kimseyle paylaşma, ekran görüntüsünü atma.
- **Konsola (Console) kimsenin verdiği kodu yapıştırma.** Discord'un oradaki
  uyarısı tam olarak bunun içindir.
- Kod tamamen açık — ne yaptığını kendin okuyabilirsin. Dört dosya, harici
  bağımlılık yok.

## Nasıl çalışıyor?

```
GET  /users/@me                        → kendi kullanıcı ID'n
GET  /users/@me/channels               → özel sohbet listesi
GET  /channels/{id}/messages?limit=100 → sayfa sayfa geriye doğru tara
DELETE /channels/{id}/messages/{msg}   → yalnızca author.id == senin ID
```

Silme işlemi ayrı bir iş parçacığında çalışır, arayüz donmaz. İlerleme bir
kuyruk üzerinden arayüze aktarılır.

## Dosya düzeni

```
cleaner.py     ana uygulama, Discord API, bağış ve token rehberi pencereleri
splash.py      açılış ekranı (dil seçimi → yükleme)
tema.py        koyu tema paleti, butonlar, anahtarlar, kartlar, ikon yardımcıları
i18n.py        dört dilin tüm metinleri
assets/        Atatürk silüeti, imza ve uygulama ikonu (exe'ye gömülür)
screenshots/   README görselleri
```

## Sık sorulanlar

**Başkasının mesajlarını silebilir miyim?**
Hayır. Program yalnızca `author.id` senin hesabına ait olan mesajları siler.

**Sunucu kanalında çalışır mı?**
Evet, o kanalda mesaj geçmişini görebiliyorsan. Kanal ID'sini elle yapıştırman gerekir.

**Neden her açılışta token istiyor?**
Diske hiçbir şey yazılmadığı için. Bu bilinçli bir tercih.

**Silinen mesajlar geri gelir mi?**
Hayır. İşlem geri alınamaz — bu yüzden deneme modu varsayılan olarak açık.

## Destek

Faydalı bulduysan destek olabilirsin — uygulamadaki **♥ Bağış Yap** butonu iki
seçenek sunar:

- **Nakit / Cash** → [ByNoGame](https://donate.bynogame.com/klevian)
- **Coin / USDT** → `0x413c2983959c53caa9ed07cae1e28f8da995257c` (BEP20 / BSC)

---

<details>
<summary><b>English</b></summary>

## Discord Message Cleaner

Deletes **only your own messages** in a conversation you choose.
Available in Turkish, English, Spanish and German.

> **Warning:** Discord's Terms of Service prohibit automating user accounts
> (self-bots). Even though this only deletes your own messages, your account may
> be suspended. Use at your own risk.

### Highlights

- **Dry run is on by default** — nothing is deleted, you only see what *would* be
- Only your own messages; system messages are skipped
- Rate-limit friendly: configurable delay + automatic retry on HTTP 429
- Four languages, switchable at runtime
- **Nothing is written to disk** — the token lives in memory only
- Max-deletions cap and text filter
- Stop button cuts the run cleanly at any time

### Install

Download `DiscordMesajTemizleyici.exe` from [Releases](../../releases), or run
from source:

```bash
python cleaner.py
```

Python 3.10+, **no external dependencies** (standard library only).

### Usage

1. Get your token — the **? How to get a token** button explains it step by step.
2. **Connect**, then pick a conversation (or paste a channel ID). Use **↻** to
   refresh the list.
3. Run once with **dry run** enabled and review the log.
4. Turn dry run off, press **Start**, confirm.

### Privacy

The token is never written to disk and is gone when you close the app. The
program talks to Discord's API only. Never paste code someone gives you into the
browser Console.

</details>
