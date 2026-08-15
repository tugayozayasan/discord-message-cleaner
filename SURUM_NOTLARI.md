# v1.0.0 — İlk sürüm

> **TÜM SORUMLULUKLAR SİZE AİTTİR, DİSCORD SİZİ BANLAYABİLİR.**
> Discord'un Hizmet Şartları kullanıcı hesaplarının otomatize edilmesini
> yasaklar. Silme işlemi geri alınamaz. Kullanımdan doğabilecek her türlü zarar
> ve yükümlülük kullanıcıya aittir.

## İndirme

| Dosya | Açıklama |
|---|---|
| `DiscordMesajTemizleyici-v1.0.0-windows.zip` | Windows için hazır uygulama (kurulum gerekmez) |
| `discord-mesaj-temizleyici-v1.0.0-kaynak.zip` | Kaynak kod |

Zip'i çıkar, `DiscordMesajTemizleyici.exe` dosyasına çift tıkla.
Python veya başka bir kurulum gerekmez.

**SmartScreen uyarısı:** dosya imzalı olmadığı için normaldir.
*Daha fazla bilgi → Yine de çalıştır*. Güvenmiyorsan kaynaktan kendin derle.

## Bu sürümde neler var

**Temel işlev**
- Seçilen özel sohbette veya sunucu kanalında yalnızca kendi mesajlarını siler
- Deneme modu varsayılan açık — ilk çalıştırmada hiçbir şey silinmez
- Maksimum silme sayısı ve metin filtresi
- Her an durdurulabilir

**Güvenlik**
- İlk açılışta sorumluluk reddi; metnin sonuna kadar okunmadan onaylanamıyor
- Ardından kısa kullanım rehberi
- Önerilen bekleme süresi 2.4 saniye, yanında açıklama balonu
- HTTP 429 (hız sınırı) alınınca otomatik bekleyip devam etme
- Silme öncesi son onay penceresi

**Arayüz**
- Koyu tema, kart düzeni, canlı sayaçlar ve renk kodlu kayıt penceresi
- Dört dil: Türkçe, English, Español, Deutsch
- Açılışta dil seçimi, uygulama içinden anında değiştirilebiliyor
- Token alma rehberi penceresi
- Sohbet listesini yenileme butonu

**Gizlilik**
- Token diske yazılmaz, yalnızca bellekte tutulur, kapanışta silinir
- Discord API dışında hiçbir yere bağlantı kurulmaz

## Bilinen sınırlamalar

- Yalnızca Windows için hazır sürüm var. Kaynaktan çalıştırmak
  Linux/macOS'ta da mümkün (`python cleaner.py`), ancak test edilmedi.
- Uygulama penceresi yaklaşık 1080 piksel yükseklik varsayar; daha kısa
  ekranlarda kendini küçültür ama sıkışık görünebilir.
- Çok eski mesajlarda Discord daha sert hız sınırı uygular; bu durumda
  program bekler, hata vermez, sadece yavaşlar.
