# Pasliga Antalya uygulaması – çalışma notları

Yanıtlar Türkçe. Kullanıcı: Pasliga Antalya halı saha ligi yöneticisi.

## Yapı
- `app/index.html` – uygulamanın tamamı (tek dosya; HTML+CSS+JS). Sekmeler: Puan Durumu, Gol Krallığı, Fikstür, Sonuçlar, Takımlar; takım/oyuncu/maç/canlı detay sayfaları (hash yönlendirme: #puan, #takim-genel-0, #oyuncu-gl-3, #mac-2, #canli-<videoId>).
- `app/data.json` – uygulamanın okuduğu veri. Uygulama bunu `https://raw.githubusercontent.com/mertkayaft-gif/pasliga/main/app/data.json` adresinden çeker (5 dk önbellek). Veri değişikliği için uygulama güncellemesi GEREKMEZ.
- `app/maclar.json` – oynanan maçlar: `{id, fx?, d:"GG.AA.YYYY", s?, saha?, l:"genel"|"gl"|"karma", h, a, hs, as, hg:[[oyuncu,gol]], ag, yt?}`
- `app/fikstur.json` – fikstür: `{id, d, s, saha, l, h, a}`. Sonucu girilen maç (aynı iki takım + aynı tarih ya da fx=id) uygulamada fikstürden kendiliğinden kalkar.
- `scripts/build_data.py <excel_klasörü> app/data.json app/maclar.json app/fikstur.json` – 4 Excel'den data.json üretir (videos listesini korur). Excel'ler kullanıcının bilgisayarında: `C:\Users\asker\Documents\Pasliga`.
- `scripts/yt_match.py`, `scripts/youtube_sync.py` – YouTube yayın başlığı → takım eşleştirme. `.github/workflows/youtube.yml` saatte bir kanalı okuyup maçlara `yt` bağlar, data.json'a `videos` yazar. Uygulama da açıkken dakikada bir kanal sayfasını (CapacitorHttp) okuyup CANLI yayınları gösterir.
- `.github/workflows/android.yml` – Capacitor 9 ile Android derlemesi. Test APK: https://github.com/mertkayaft-gif/pasliga/releases/download/test-surumu/pasliga.apk . KEYSTORE_BASE64/KEYSTORE_PASSWORD/KEY_ALIAS/KEY_PASSWORD gizli değerleri varsa imzalı `pasliga.aab` → release `play-store`. Paket adı: com.pasliga.antalya (değişmez).
- `PRIVACY.md` – Play Store gizlilik politikası.

## Kurallar
- Takım adları her yerde PUAN TABLOSUNDAKİ yazımla. Bilinen eşleşmeler: Kristal Gücü/Kristal Hotel → KRİSTAL OTEL FC; Burukhan → BURUKAN HALI YIKAMA DİNAMO ANTALYA; Avcu Empire → AVCUOĞLU EMPİRE; Kayhan Reklam Rezerve → KAYHAN REZERVE; Yüce Attelia → YÜCE ATTALLİA; La Golazo → GOLAZO FC; Waltor → VALTOR; Gebremspor → GEBREM CITY; Piranalar → PİRANA FC. Emin olunmayan adı kullanıcıya sor.
- Ligler arası (karma) maç: her takımın sonucu kendi liginin tablosuna; maç iki ligin sekmesinde de görünür.
- Geçmiş maçlar sadece Sonuçlar'a eklenir; Excel toplamlarına tekrar eklenmez.
- YouTube kanalı: https://www.youtube.com/@PasligAntalya (UC7ARN4XIPTOjmKv4YlAICRA). Başlık düzeni: "PASLİGA ANTALYA TAKIM VS TAKIM".
- Push etmeden önce `git pull --rebase` (YouTube iş akışı saatte bir commit atıyor).
- Tasarım: koyu yeşil #0b5c02, yeşil #12a806, açık yeşil #7fe06a, zemin #eef8ea; Montserrat 800/900 + Inter. Değişiklikten sonra 360px genişlikte ekran görüntüsüyle kontrol et.
- Tasarım/özellik değişikliği yeni APK/AAB gerektirir (push sonrası otomatik derlenir); veri değişikliği gerektirmez.

## Açık işler (15.12.2026)
- 18.12 Cuma 21:00 "Blackjack – REZERVE": hangi rezerve takım olduğu soruldu.
- 14.12 Vızır Vızır – Kayhan Rezerve golcüleri (Şükrü, Hasan, Ömür) gol listesinde Kayhan Reklam'da kayıtlı; doğrulanacak.
- Canlı yayın algılaması gerçek bir yayında henüz test edilmedi.
- Play Store: kullanıcı GitHub'a 4 gizli değeri ekleyecek, Play Console hesabı açacak, 12+ test kullanıcısıyla 14 gün kapalı test.
- iPhone sürümü: Apple Developer hesabı (99 $/yıl) sonrası, aynı koddan Capacitor iOS + TestFlight.
