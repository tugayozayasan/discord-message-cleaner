# v1.25

> **ALL RESPONSIBILITY IS YOURS. DISCORD MAY BAN YOU.**
> Discord's Terms of Service prohibit automating user accounts. Deletion cannot
> be undone. Any damage or liability arising from use is entirely the user's.

## Download

| File | Description |
|---|---|
| `DiscordMesajTemizleyici-v1.25-windows.zip` | Ready-to-run app for Windows (no installation) |
| `discord-message-cleaner-v1.25-kaynak.zip` | Source code |

Extract the zip and double-click `DiscordMesajTemizleyici.exe`.
No Python or any other installation is required.

**SmartScreen warning:** expected, because the file is not signed with a
code-signing certificate. *More info → Run anyway*. If you would rather not trust
it, build it yourself from source.

## What's in this release

**Core**
- Deletes only your own messages in a selected direct message or server channel
- **Servers and channels are listed automatically** — no need to hunt for channel IDs
- **Date range selection** — two dates in a separate window; a side left empty means no limit
- Maximum deletion count and text filter
- Dry run on by default — nothing is deleted on the first run
- Can be stopped at any time

**Safety**
- Disclaimer on first launch; cannot be accepted without scrolling to the end
- A short usage guide follows
- Recommended delay is **2.4 seconds**, with an explanatory (i) tooltip next to it
- **Run test** button: checks your token, permissions, selected channel and delay
  setting without deleting anything
- Automatic wait-and-retry on HTTP 429 (rate limit)
- Final confirmation dialog before real deletion

**Interface**
- Dark theme, card layout, live counters and a colour-coded log
- **Progress indicator** — a percentage when the target is known, a flowing bar when it isn't
- Collapsible cards; the left column scrolls, so everything is reachable on small screens
- Four languages: Turkish, English, Spanish, German
- Language chosen at startup, switchable inside the app instantly
- Built-in token guide window
- Refresh buttons for the conversation and server lists

**Privacy**
- The token is never written to disk; it lives in memory only and is erased on exit
- The program connects to Discord's API and nowhere else

## Known limitations

- **Windows** only. Running from source on Linux/macOS may work but is untested
  and unsupported.
- The executable is unsigned, hence the SmartScreen warning.
- Discord applies harsher rate limits on very old messages; the program waits it
  out — it does not fail, it just slows down.

## License

[MIT](LICENSE)

---

<details>
<summary><b>🇹🇷 Türkçe</b></summary>

<br>

> **TÜM SORUMLULUKLAR SİZE AİTTİR, DİSCORD SİZİ BANLAYABİLİR.**
> Discord'un Hizmet Şartları kullanıcı hesaplarının otomatize edilmesini
> yasaklar. Silme işlemi geri alınamaz. Kullanımdan doğabilecek her türlü zarar
> ve yükümlülük kullanıcıya aittir.

### İndirme

| Dosya | Açıklama |
|---|---|
| `DiscordMesajTemizleyici-v1.25-windows.zip` | Windows için hazır uygulama (kurulum gerekmez) |
| `discord-message-cleaner-v1.25-kaynak.zip` | Kaynak kod |

Zip'i çıkar, `DiscordMesajTemizleyici.exe` dosyasına çift tıkla.
Python veya başka bir kurulum gerekmez.

**SmartScreen uyarısı:** dosya kod imzalama sertifikasıyla imzalı olmadığı için
normaldir. *Daha fazla bilgi → Yine de çalıştır*. Güvenmiyorsan kaynaktan kendin
derleyebilirsin.

### Bu sürümde neler var

**Temel işlev**
- Seçilen özel sohbette veya sunucu kanalında yalnızca kendi mesajlarını siler
- **Sunucu ve kanal listesi otomatik çekiliyor** — kanal ID'si aramaya gerek yok
- **Tarih aralığı seçimi** — ayrı pencerede iki tarih, boş bırakılan taraf sınırsız
- Maksimum silme sayısı ve metin filtresi
- Deneme modu varsayılan açık — ilk çalıştırmada hiçbir şey silinmez
- Her an durdurulabilir

**Güvenlik**
- İlk açılışta sorumluluk reddi; metnin sonuna kadar okunmadan onaylanamıyor
- Ardından kısa kullanım rehberi
- Önerilen bekleme süresi **2.4 saniye**, yanında açıklama balonlu (i) simgesi
- **Test Et** butonu: hiçbir şey silmeden token, izinler, seçili kanal ve
  bekleme süresi kontrol ediliyor
- HTTP 429 (hız sınırı) alınınca otomatik bekleyip devam etme
- Silme öncesi son onay penceresi

**Arayüz**
- Koyu tema, kart düzeni, canlı sayaçlar ve renk kodlu kayıt penceresi
- **İlerleme göstergesi** — hedef belliyse yüzde, değilse akan çubuk
- Katlanabilir kartlar; sol sütun kaydırılabiliyor, küçük ekranlarda da her ayara erişiliyor
- Dört dil: Türkçe, English, Español, Deutsch
- Açılışta dil seçimi, uygulama içinden anında değiştirilebiliyor
- Token alma rehberi penceresi
- Sohbet ve sunucu listeleri için yenileme butonları

**Gizlilik**
- Token diske yazılmaz, yalnızca bellekte tutulur, kapanışta silinir
- Discord API dışında hiçbir yere bağlantı kurulmaz

### Bilinen sınırlamalar

- Yalnızca **Windows** hedefleniyor. Kaynaktan Linux/macOS'ta çalışması muhtemel
  ama test edilmedi ve desteklenmiyor.
- Exe imzasız; SmartScreen uyarısı bu yüzden.
- Çok eski mesajlarda Discord daha sert hız sınırı uygular; program bekler,
  hata vermez, sadece yavaşlar.

### Lisans

[MIT](LICENSE)

</details>
