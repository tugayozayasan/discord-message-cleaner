<div align="center">

<img src="screenshots/01-splash-dil-secimi.png" width="700" alt="Açılış ekranı ve dil seçimi">

# Discord Mesaj Temizleyici

**Seçtiğin sohbette sadece kendi attığın mesajları siler.**

Türkçe · English · Español · Deutsch

[![Son sürüm](https://img.shields.io/github/v/release/KULLANICI_ADIN/discord-mesaj-temizleyici?label=son%20s%C3%BCr%C3%BCm&color=E30A17)](../../releases/latest)
[![İndirme](https://img.shields.io/github/downloads/KULLANICI_ADIN/discord-mesaj-temizleyici/total?label=indirme&color=3BA55D)](../../releases)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Bağımlılık](https://img.shields.io/badge/bağımlılık-yok-brightgreen)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4)
[![Lisans](https://img.shields.io/badge/lisans-MIT-yellow)](LICENSE)

### ⬇️ [**Son sürümü indir**](../../releases/latest)

</div>

---

> [!CAUTION]
> ## TÜM SORUMLULUKLAR SİZE AİTTİR, DİSCORD SİZİ BANLAYABİLİR.
>
> Discord'un Hizmet Şartları, kullanıcı hesaplarının API üzerinden otomatize
> edilmesini (self-bot) **açıkça yasaklar.** Kendi mesajlarınızı siliyor olsanız
> bile hesabınız uyarılabilir, kısıtlanabilir veya kalıcı olarak kapatılabilir.
>
> Silme işlemi **geri alınamaz.** Kullanımdan doğabilecek her türlü veri kaybı,
> hesap kaybı, maddi/manevi zarar ve hukuki yükümlülük tamamen kullanıcıya
> aittir. Yazılım "olduğu gibi" sunulur, hiçbir garanti verilmez.
>
> Program ilk açılışta bu metnin tamamını gösterir ve **sonuna kadar okumadan
> onaylatmaz.**

## Neden?

Discord'da bir sohbetteki eski mesajlarını toplu silmenin bir yolu yok — tek tek,
elle silmen gerekiyor. Yüzlerce mesaj varsa bu saatler sürer. Bu program o işi
senin yerine, kontrollü ve yavaş bir şekilde yapar.

## Öne çıkanlar

| | |
|---|---|
| 🛡️ **Deneme modu varsayılan açık** | İlk çalıştırmada hiçbir şey silinmez, sadece ne silineceği listelenir |
| 👤 **Sadece senin mesajların** | Karşı tarafın mesajlarına dokunmaz, silinemez sistem mesajlarını atlar |
| 🐢 **Önerilen 2.4 sn bekleme** | Altına düşmek bot olarak algılanma riskini artırır — uygulama bunu (i) ile uyarır |
| ♻️ **Otomatik yeniden deneme** | HTTP 429 (hız sınırı) alınca bekleyip kaldığı yerden devam eder |
| 🌍 **4 dil** | Açılışta seçilir, uygulama içinden anında değiştirilebilir |
| 🔒 **Diske hiçbir şey yazmaz** | Token yalnızca bellekte tutulur, program kapanınca gider |
| 🏠 **Sunucu kanalları** | Sunucu ve kanal listesi otomatik çekilir, ID aramaya gerek yok |
| 📅 **Tarih aralığı** | "Şu tarihten öncekiler" gibi seçim; ayrı pencerede, ekranı doldurmadan |
| 📊 **İlerleme göstergesi** | Hedef belliyse yüzde, değilse akan çubuk |
| 🧪 **Test Et** | Tek tuşla bağlantı, izin ve kanal kontrolü — hiçbir şey silinmeden |
| 🎯 **Filtreler** | Maksimum silme sayısı ve metin filtresi |
| ⏹️ **Her an durdurulabilir** | Durdur butonu işlemi temiz keser |

## Nasıl görünüyor?

<div align="center">

### 1 · Açılış — dil seçimi
<img src="screenshots/01-splash-dil-secimi.png" width="680">

### 2 · Sorumluluk reddi
Metnin sonuna kadar okunmadan onay kutusu ve **Onaylıyorum** butonu açılmaz.

<img src="screenshots/02-sorumluluk-reddi.png" width="620">

### 3 · Kısa kullanım rehberi
<img src="screenshots/03-nasil-kullanilir.png" width="620">

### 4 · Ana pencere
<img src="screenshots/04-uygulama-tr.png" width="680">

### 5 · English
<img src="screenshots/05-uygulama-en.png" width="680">

<table>
<tr>
<td width="52%" valign="top"><b>Token rehberi</b><br><br><img src="screenshots/06-token-rehberi.png"></td>
<td width="48%" valign="top"><b>Bağış</b><br><br><img src="screenshots/07-bagis.png"></td>
</tr>
<tr>
<td valign="top"><b>Tarih aralığı</b><br><br><img src="screenshots/08-tarih-araligi.png"></td>
<td valign="top"><b>Sistem testi</b><br><br><img src="screenshots/09-sistem-testi.png"></td>
</tr>
</table>

</div>

## Kurulum

### Hazır sürüm — önerilen

1. [**Releases**](../../releases/latest) sayfasına git.
2. `DiscordMesajTemizleyici-vX.Y.Z-windows.zip` dosyasını indir.
3. Zip'ten çıkar, `DiscordMesajTemizleyici.exe` dosyasına çift tıkla.

Kurulum gerekmez, Python gerekmez, tek dosyadır.

> **Windows SmartScreen uyarısı verirse:** dosya kod imzalama sertifikasıyla
> imzalanmadığı için normaldir. **Daha fazla bilgi → Yine de çalıştır**.
> Güvenmiyorsan kaynaktan kendin derleyebilirsin (aşağıda).

### Kaynaktan çalıştırma

```bash
git clone https://github.com/KULLANICI_ADIN/discord-mesaj-temizleyici.git
cd discord-mesaj-temizleyici
python cleaner.py
```

Python 3.10+ yeterli. **Hiçbir harici bağımlılık yok** — sadece standart
kütüphane (`tkinter`, `urllib`).

### Kendi exe'ni derleme

```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name DiscordMesajTemizleyici --icon "assets/appicon.ico" --add-data "assets;assets" cleaner.py
```

## Kullanım

1. **Token'ı al.** Uygulamadaki **? Token nasıl alınır?** butonu adım adım anlatır.
2. **Bağlan.** Sağ üstteki rozet yeşile döner, özel sohbetlerin listelenir.
   Liste eskiyse yanındaki **↻** ile yenile.
3. **Sohbeti seç.** Sohbet kartındaki **Özel sohbet / Sunucu** anahtarıyla kaynağı
   değiştir. Sunucu seçersen sunucularının ve o sunucunun yazı kanallarının
   listesi otomatik gelir — kanal ID'si aramana gerek yok.
4. **İstersen tarih aralığı ver.** Ayarlar kartındaki **Tarih aralığı seç**
   butonu küçük bir pencere açar; iki tarihi seçersin, boş bıraktığın taraf
   sınırsız sayılır.
5. **Test Et'e bas.** Hiçbir şey silmeden token, izinler, seçili kanal ve bekleme
   süren kontrol edilir.
6. **Önce deneme modunda çalıştır.** Hiçbir şey silinmez; kayıt penceresinde
   nelerin silineceğini görürsün.
7. Liste doğruysa deneme modunu kapat, **Başlat** → onayla.

### Ayarlar

| Ayar | Anlamı |
|---|---|
| **Bekleme (sn)** | Silmeler arası duraklama. **Önerilen `2.4`.** Bu değerin altına düşmek Discord tarafından bot olarak algılanma ve ban riskini belirgin şekilde artırır. |
| **Maksimum silme** | `0` = sınırsız. İlk denemede `10`–`20` öneririm. |
| **Metin filtresi** | Boş = tüm mesajlar. Doluysa sadece o metni içeren mesajlar silinir. |

## Güvenlik ve gizlilik

- Token **diske yazılmaz**, yalnızca bellekte tutulur ve program kapanınca gider.
- Program yalnızca Discord'un kendi API'sine bağlanır; başka hiçbir yere veri göndermez.
- Token'ın hesabının tam anahtarıdır: kimseyle paylaşma, ekran görüntüsünü atma.
- **Konsola (Console) kimsenin verdiği kodu yapıştırma.** Discord'un oradaki
  uyarısı tam olarak bunun içindir.
- Kod tamamen açık — ne yaptığını kendin okuyabilirsin. Beş dosya, harici
  bağımlılık yok.
- Exe kod imzalama sertifikasıyla **imzalı değildir**; SmartScreen uyarısı bu
  yüzdendir. Güvenmiyorsan kaynaktan kendin derle.

## Nasıl çalışıyor?

```
GET    /users/@me                        → kendi kullanıcı ID'n
GET    /users/@me/channels               → özel sohbet listesi
GET    /channels/{id}/messages?limit=100 → sayfa sayfa geriye doğru tara
DELETE /channels/{id}/messages/{msg}     → yalnızca author.id == senin ID
```

Silme işlemi ayrı bir iş parçacığında çalışır, arayüz donmaz. İlerleme bir kuyruk
üzerinden arayüze aktarılır. HTTP 429 alınırsa `retry_after` kadar beklenip
tekrar denenir.

## Dosya düzeni

```
cleaner.py     ana uygulama, Discord API, tarih/test/bağış/token pencereleri
onay.py        sorumluluk reddi + kullanım rehberi ekranı
splash.py      açılış ekranı (dil seçimi → yükleme)
tema.py        koyu tema, butonlar, anahtarlar, kartlar, tarih seçici, ipucu balonu
i18n.py        dört dilin tüm metinleri
assets/        bayrak, Atatürk silüeti, imza ve uygulama ikonu (exe'ye gömülür)
screenshots/   README görselleri
```

## Sık sorulanlar

**Başkasının mesajlarını silebilir miyim?**
Hayır. Program yalnızca `author.id` senin hesabına ait olan mesajları siler.

**Sunucu kanalında çalışır mı?**
Evet. Sohbet kartından **Sunucu**'ya geç; sunucuların ve kanalların listelenir.
O kanalda mesaj geçmişini görebiliyor olman yeterli.

**Neden her açılışta token istiyor?**
Diske hiçbir şey yazılmadığı için. Bu bilinçli bir tercih.

**Silinen mesajlar geri gelir mi?**
Hayır. İşlem geri alınamaz — bu yüzden deneme modu varsayılan olarak açık.

**Bekleme süresini 0.3'e düşürsem ne olur?**
Çok daha hızlı olur ama Discord'un bot tespitine takılma ihtimalin ciddi şekilde
artar. Önerilen değer 2.4 saniyedir.

## Destek

Faydalı bulduysan destek olabilirsin — uygulamadaki **♥ Bağış Yap** butonu iki
seçenek sunar:

- **Nakit / Cash** → [ByNoGame](https://donate.bynogame.com/klevian)
- **Coin / USDT** → `0x413c2983959c53caa9ed07cae1e28f8da995257c` (BEP20 / BSC)

---

<details>
<summary><b>🇬🇧 English</b></summary>

<br>

## Discord Message Cleaner

Deletes **only your own messages** in a conversation you choose.
Available in Turkish, English, Spanish and German.

> ### ⚠️ ALL RESPONSIBILITY IS YOURS. DISCORD MAY BAN YOU.
>
> Discord's Terms of Service explicitly prohibit automating user accounts
> (self-bots). Even though this only deletes your own messages, your account may
> be warned, restricted or permanently disabled. Deletion **cannot be undone**.
> Any data loss, account loss, damage or legal liability arising from use is
> entirely yours. The software is provided "as is", without warranty of any kind.
>
> On first launch the app shows this disclaimer in full and **will not let you
> accept it without scrolling to the end.**

### Highlights

- **Dry run is on by default** — nothing is deleted, you only see what *would* be
- Only your own messages; system messages are skipped
- **Recommended delay is 2.4 s** — going lower raises the risk of being flagged
  as a bot; the app warns you about this via the (i) icon
- Automatic wait-and-retry on HTTP 429
- Four languages, switchable at runtime
- **Nothing is written to disk** — the token lives in memory only
- Max-deletions cap and text filter
- Stop button cuts the run cleanly at any time

### Install

Download the latest zip from [**Releases**](../../releases/latest), extract it and
run `DiscordMesajTemizleyici.exe`. No installation, no Python needed.

Or run from source (Python 3.10+, **no external dependencies**):

```bash
python cleaner.py
```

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


## Lisans

[MIT](LICENSE) — kullanabilir, değiştirebilir, dağıtabilirsin. Yazılım "olduğu
gibi" sunulur, hiçbir garanti verilmez.
