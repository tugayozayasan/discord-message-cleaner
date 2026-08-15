# v1.25

> **TÜM SORUMLULUKLAR SİZE AİTTİR, DİSCORD SİZİ BANLAYABİLİR.**
> Discord'un Hizmet Şartları kullanıcı hesaplarının otomatize edilmesini
> yasaklar. Silme işlemi geri alınamaz. Kullanımdan doğabilecek her türlü zarar
> ve yükümlülük kullanıcıya aittir.

## İndirme

| Dosya | Açıklama |
|---|---|
| `DiscordMesajTemizleyici-v1.25-windows.zip` | Windows için hazır uygulama (kurulum gerekmez) |
| `discord-mesaj-temizleyici-v1.25-kaynak.zip` | Kaynak kod |

Zip'i çıkar, `DiscordMesajTemizleyici.exe` dosyasına çift tıkla.
Python veya başka bir kurulum gerekmez.

**SmartScreen uyarısı:** dosya kod imzalama sertifikasıyla imzalı olmadığı için
normaldir. *Daha fazla bilgi → Yine de çalıştır*. Güvenmiyorsan kaynaktan kendin
derleyebilirsin.

## Bu sürümde neler var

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
- Sol sütun kaydırılabilir; küçük ekranlarda da her ayara erişilebiliyor
- Dört dil: Türkçe, English, Español, Deutsch
- Açılışta dil seçimi, uygulama içinden anında değiştirilebiliyor
- Token alma rehberi penceresi
- Sohbet ve sunucu listeleri için yenileme butonları

**Gizlilik**
- Token diske yazılmaz, yalnızca bellekte tutulur, kapanışta silinir
- Discord API dışında hiçbir yere bağlantı kurulmaz

## Bilinen sınırlamalar

- Yalnızca **Windows** hedefleniyor. Kaynaktan Linux/macOS'ta çalışması muhtemel
  ama test edilmedi ve desteklenmiyor.
- Exe imzasız; SmartScreen uyarısı bu yüzden.
- Çok eski mesajlarda Discord daha sert hız sınırı uygular; program bekler,
  hata vermez, sadece yavaşlar.

## Lisans

[MIT](LICENSE)
