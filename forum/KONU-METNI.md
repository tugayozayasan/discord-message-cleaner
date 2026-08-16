# Forum paylaşımı — hazır metinler

Görseller `forum/` klasöründe:

| Dosya | Nerede kullan |
|---|---|
| `01-kapak.png` | Konunun en başı |
| `02-anlatimli-ekran.png` | "Nasıl görünüyor" bölümü |
| `03-adimlar.png` | "Nasıl kullanılır" bölümü |

---

## KONU BAŞLIĞI — SEO uyumlu

Aranan kelime **başta** olacak şekilde yazıldı. İnsanlar Google'a ve forum
aramasına "discord toplu mesaj silme", "discord mesaj silme programı" gibi
yazıyor; başlık bu kalıplarla başlamalı.

### Önerilen (en çok aranan kalıp)

Forumların çoğunda başlık sınırı **100 karakter**. Aşağıdakiler bu sınıra
uygun, `[PAYLAŞIM]` etiketi dahil ölçüldü.

```
[PAYLAŞIM] Discord Toplu Mesaj Silme Programı — Kendi Mesajlarını Otomatik Sil (Ücretsiz)
```

<sub>89 karakter · etiketsiz kullanacaksan `[PAYLAŞIM] ` kısmını sil, 78 olur.</sub>

### Alternatifler

| Başlık | Hedeflediği arama |
|---|---|
| `Discord Mesaj Silme Programı: Toplu ve Otomatik Sohbet Temizleme (Açık Kaynak)` | "discord mesaj silme programı" |
| `Discord'da Tüm Mesajlarını Toplu Silme — Ücretsiz Program, Kurulum Yok` | "discord tüm mesajları silme" |
| `Discord DM ve Sunucu Mesajlarını Toplu Silme Aracı — Kendi Mesajların İçin` | "discord dm mesaj silme" |
| `Discord Sohbet Temizleme Programı — Eski Mesajlarını Tek Tek Silmekten Kurtul` | "discord sohbet temizleme" |
| `Discord Mesajları Nasıl Toplu Silinir? Ücretsiz Program (Windows, Türkçe)` | "discord mesaj nasıl silinir" |

### Başlık yazarken kurallar

- **Anahtar kelime en başta.** `[PAYLAŞIM]`, `[ARAÇ]` gibi etiketler kelimeyi
  geriye iter. Forum zorunlu tutmuyorsa kullanma; tutuyorsa etiketten hemen
  sonra anahtar kelime gelsin: `[PAYLAŞIM] Discord Toplu Mesaj Silme Programı...`
- **60-70 karakter** ideal. Google başlığın sonunu kesiyor, önemli kelimeler
  başta olsun.
- **"Discord" kelimesi mutlaka geçsin** — aramaların hepsi onunla başlıyor.
- **Değer kelimeleri ekle:** ücretsiz, otomatik, toplu, program, kurulum yok.
  İnsanlar bunları arıyor ve tıklama oranını artırıyor.
- **Aynı kelimeyi tekrarlama.** "Discord Discord mesaj silme silme" gibi
  doldurma yapma; hem okunmuyor hem spam sayılıyor.
- **Konunun ilk paragrafında da anahtar kelime geçsin.** Arama motoru başlıkla
  içeriğin uyumuna bakıyor — metindeki "Discord'da bir sohbetteki eski
  mesajlarınızı toplu silmenin yolu yok" cümlesi bu işi görüyor.

## KONU İÇERİĞİ — BBCode (çoğu Türk forumu)

```bbcode
[CENTER][IMG]KAPAK_GORSELI_LINKI[/IMG][/CENTER]

[SIZE=5][B]Discord Mesaj Temizleyici[/B][/SIZE]
Seçtiğin sohbette [B]sadece kendi[/B] attığın mesajları siler.

Merhaba arkadaşlar,

Discord'da bir sohbetteki eski mesajlarınızı toplu silmenin yolu yok — tek tek,
elle silmeniz gerekiyor. Yüzlerce mesaj varsa bu saatler sürüyor. Bu iş için
kendime bir program yazdım, işinize yarar diye paylaşıyorum.

Tamamen [B]ücretsiz[/B] ve [B]açık kaynak[/B]. Kod GitHub'da, isteyen okur,
isteyen kendi derler.

[HR][/HR]

[SIZE=4][B][COLOR=#e30a17]⚠ ÖNEMLİ UYARI — ÖNCE BUNU OKUYUN[/COLOR][/B][/SIZE]

[B]TÜM SORUMLULUK SİZE AİTTİR. DISCORD SİZİ BANLAYABİLİR.[/B]

Discord'un Hizmet Şartları, kullanıcı hesaplarının API üzerinden otomatize
edilmesini (self-bot) açıkça yasaklar. Kendi mesajlarınızı siliyor olsanız bile
hesabınız uyarılabilir, kısıtlanabilir veya kalıcı olarak kapatılabilir.

Silme işlemi [B]geri alınamaz.[/B] Doğabilecek her türlü veri kaybı, hesap kaybı
ve zarardan kullanıcı sorumludur. Yazılım "olduğu gibi" sunulur, garanti verilmez.

Program zaten ilk açılışta bu uyarıyı tam metin gösteriyor ve sonuna kadar
okumadan onaylatmıyor.

[HR][/HR]

[SIZE=4][B]Neler yapıyor?[/B][/SIZE]

[LIST]
[*][B]Deneme modu varsayılan açık[/B] — ilk çalıştırmada hiçbir şey silinmez,
sadece nelerin silineceğini listeler. Kontrol edip öyle devam edersiniz.
[*][B]Sadece sizin mesajlarınız[/B] — karşı tarafın mesajlarına dokunmaz.
Silinemeyen sistem mesajlarını atlar.
[*][B]2.4 saniye güvenli bekleme[/B] — Discord'un bot tespitine takılmamak için.
Altına düşerseniz program sizi uyarıyor.
[*][B]Otomatik yeniden deneme[/B] — hız sınırına takılırsa bekleyip kaldığı
yerden devam eder, iş yarım kalmaz.
[*][B]Sunucu kanalları[/B] — sunucularınız ve kanallarınız otomatik listelenir,
kanal ID'si aramanıza gerek yok.
[*][B]Tarih aralığı[/B] — "şu tarihten öncekiler" gibi seçim yapabilirsiniz.
[*][B]Metin filtresi[/B] — sadece belirli bir kelime geçen mesajları silebilirsiniz.
[*][B]Test Et butonu[/B] — hiçbir şey silmeden bağlantınızı, izinlerinizi ve
seçili kanalı kontrol eder.
[*][B]4 dil[/B] — Türkçe, İngilizce, İspanyolca, Almanca.
[*][B]Her an durdurulabilir[/B] — Durdur butonu işlemi temiz keser.
[/LIST]

[HR][/HR]

[SIZE=4][B]Gizlilik — bu kısım önemli[/B][/SIZE]

[LIST]
[*]Token [B]diske yazılmaz[/B]. Sadece bellekte tutulur, programı kapatınca gider.
Bu yüzden her açılışta tekrar yapıştırmanız gerekiyor — bilerek böyle yaptım.
[*]Program yalnızca Discord'un kendi API'sine bağlanır. Başka hiçbir yere veri
göndermez.
[*]Kod tamamen açık. Ne yaptığını kendiniz okuyabilirsiniz — toplam beş dosya,
harici kütüphane bile kullanmıyor.
[*]Token'ınız hesabınızın tam anahtarıdır: kimseyle paylaşmayın, ekran görüntüsü
atmayın.
[*][B]Tarayıcı konsoluna kimsenin verdiği kodu yapıştırmayın.[/B] Discord'un
oradaki uyarısı tam olarak bunun içindir.
[/LIST]

[HR][/HR]

[SIZE=4][B]Nasıl görünüyor?[/B][/SIZE]

[CENTER][IMG]ANLATIMLI_GORSEL_LINKI[/IMG][/CENTER]

[SIZE=4][B]Nasıl kullanılır?[/B][/SIZE]

[CENTER][IMG]ADIMLAR_GORSELI_LINKI[/IMG][/CENTER]

Özetle: dilinizi seçin → uyarıyı okuyup onaylayın → token'ınızı yapıştırıp
bağlanın → sohbeti seçin → [B]önce deneme modunda çalıştırın[/B] → liste doğruysa
deneme modunu kapatıp başlatın.

Token almayı bilmiyorsanız programın içinde [B]"? Token nasıl alınır?"[/B] diye
bir buton var, adım adım anlatıyor.

[HR][/HR]

[SIZE=4][B]İndirme[/B][/SIZE]

[B]GitHub:[/B] https://github.com/tugayozayasan/discord-message-cleaner

[B]Doğrudan indir (.exe):[/B]
https://github.com/tugayozayasan/discord-message-cleaner/raw/main/dist/DiscordMesajTemizleyici.exe

Kurulum yok, Python yok. İndir, çift tıkla, çalışır.

[B]Not:[/B] Windows SmartScreen uyarısı verebilir. Dosya kod imzalama
sertifikasıyla imzalı olmadığı için normaldir (sertifika yıllık birkaç yüz dolar).
[I]Daha fazla bilgi → Yine de çalıştır[/I] diyerek geçebilirsiniz. Güvenmiyorsanız
kaynak kod GitHub'da, kendiniz derleyebilirsiniz.

[B]Sistem:[/B] Windows. Python gerekmiyor.
[B]Lisans:[/B] MIT — kullanın, değiştirin, dağıtın.

[HR][/HR]

Soru, hata bildirimi veya öneriniz olursa konuya yazın, elimden geldiğince
yardımcı olurum. İşinize yararsa GitHub'da bir yıldız bırakırsanız sevinirim.

İyi forumlar.
```

---

## KONU İÇERİĞİ — Markdown (Discord, Reddit, GitHub Discussions)

```markdown
![Discord Mesaj Temizleyici](KAPAK_GORSELI_LINKI)

## Discord Mesaj Temizleyici

Seçtiğin sohbette **sadece kendi** attığın mesajları siler.

Merhaba arkadaşlar,

Discord'da bir sohbetteki eski mesajlarınızı toplu silmenin yolu yok — tek tek, elle silmeniz gerekiyor. Yüzlerce mesaj varsa bu saatler sürüyor. Bu iş için kendime bir program yazdım, işinize yarar diye paylaşıyorum. Tamamen ücretsiz ve açık kaynak.

---

### ⚠️ ÖNEMLİ UYARI — ÖNCE BUNU OKUYUN

**TÜM SORUMLULUK SİZE AİTTİR. DISCORD SİZİ BANLAYABİLİR.**

Discord'un Hizmet Şartları, kullanıcı hesaplarının API üzerinden otomatize edilmesini (self-bot) açıkça yasaklar. Kendi mesajlarınızı siliyor olsanız bile hesabınız uyarılabilir, kısıtlanabilir veya kalıcı olarak kapatılabilir.

Silme işlemi **geri alınamaz.** Doğabilecek her türlü veri kaybı, hesap kaybı ve zarardan kullanıcı sorumludur. Yazılım "olduğu gibi" sunulur, garanti verilmez.

Program ilk açılışta bu uyarıyı tam metin gösteriyor ve sonuna kadar okumadan onaylatmıyor.

---

### Neler yapıyor?

- **Deneme modu varsayılan açık** — ilk çalıştırmada hiçbir şey silinmez, sadece nelerin silineceğini listeler
- **Sadece sizin mesajlarınız** — karşı tarafa dokunmaz, sistem mesajlarını atlar
- **2.4 saniye güvenli bekleme** — bot tespitine takılmamak için; altına düşerseniz uyarır
- **Otomatik yeniden deneme** — hız sınırına takılırsa bekleyip devam eder
- **Sunucu kanalları** — sunucu ve kanal listesi otomatik gelir, ID aramaya gerek yok
- **Tarih aralığı** — "şu tarihten öncekiler" gibi seçim
- **Metin filtresi** — sadece belirli kelime geçenleri sil
- **Test Et** — hiçbir şey silmeden bağlantı, izin ve kanal kontrolü
- **4 dil** — Türkçe, İngilizce, İspanyolca, Almanca
- **Her an durdurulabilir**

### Gizlilik

- Token **diske yazılmaz**, sadece bellekte durur, kapanınca gider
- Yalnızca Discord API'sine bağlanır, başka hiçbir yere veri gitmez
- Kod tamamen açık — beş dosya, harici kütüphane yok
- Token'ınızı kimseyle paylaşmayın, ekran görüntüsü atmayın
- **Tarayıcı konsoluna kimsenin verdiği kodu yapıştırmayın**

### Nasıl görünüyor?

![Ana ekran](ANLATIMLI_GORSEL_LINKI)

### Nasıl kullanılır?

![Adımlar](ADIMLAR_GORSELI_LINKI)

Dilinizi seçin → uyarıyı okuyup onaylayın → token'ı yapıştırıp bağlanın → sohbeti seçin → **önce deneme modunda çalıştırın** → liste doğruysa deneme modunu kapatıp başlatın.

Token almayı bilmiyorsanız programın içinde **"? Token nasıl alınır?"** butonu adım adım anlatıyor.

### İndirme

**GitHub:** https://github.com/tugayozayasan/discord-message-cleaner

**Doğrudan indir (.exe):** https://github.com/tugayozayasan/discord-message-cleaner/raw/main/dist/DiscordMesajTemizleyici.exe

Kurulum yok, Python yok. İndir, çift tıkla, çalışır.

> **Not:** Windows SmartScreen uyarısı verebilir — dosya imzalı olmadığı için normaldir. *Daha fazla bilgi → Yine de çalıştır*. Güvenmiyorsanız kaynaktan kendiniz derleyebilirsiniz.

**Sistem:** Windows · **Lisans:** MIT

---

Soru, hata bildirimi veya öneriniz olursa yazın. İşinize yararsa GitHub'da yıldız bırakırsanız sevinirim.
```

---

## Görselleri nasıl ekleyeceksin?

Forumların çoğu doğrudan dosya yüklemene izin verir — o zaman `[IMG]` etiketine
gerek kalmaz, sürükle bırak yeterli.

İzin vermiyorsa görselleri bir yere yükleyip linkini `KAPAK_GORSELI_LINKI` vb.
yerlere yapıştır. En kolayı: görseller zaten GitHub'da, şu adresler doğrudan
çalışır:

```
https://raw.githubusercontent.com/tugayozayasan/discord-message-cleaner/main/forum/01-kapak.png
https://raw.githubusercontent.com/tugayozayasan/discord-message-cleaner/main/forum/02-anlatimli-ekran.png
https://raw.githubusercontent.com/tugayozayasan/discord-message-cleaner/main/forum/03-adimlar.png
```

(Bunlar `forum/` klasörünü push ettikten sonra çalışır.)

## Paylaşırken dikkat

- **Uyarı bölümünü silme.** Hem dürüst olur hem de "banlandım" diyen birine karşı
  seni korur.
- Forumun kurallarına bak — bazı forumlar Discord ToS'una aykırı araç paylaşımını
  yasaklıyor. Yasaksa paylaşma, konu silinir ve uyarı alırsın.
- Konuyu açtıktan sonra gelen soruları cevaplamaya çalış; ilk birkaç saat önemli.
