# Pasliga Antalya uygulaması – çalışma notları

Yanıtlar Türkçe. Kullanıcı: Pasliga Antalya halı saha ligi yöneticisi.

## Yapı
- `app/index.html` – uygulamanın tamamı (tek dosya; HTML+CSS+JS). Sekmeler: Puan Durumu, Gol Krallığı, Fikstür, Sonuçlar, Takımlar; takım/oyuncu/maç/canlı detay sayfaları (hash yönlendirme: #puan, #takim-genel-0, #oyuncu-gl-3, #mac-2, #canli-<videoId>).
- `app/data.json` – uygulamanın okuduğu veri. Uygulama bunu `https://raw.githubusercontent.com/mertkayaft-gif/pasliga/main/app/data.json` adresinden çeker (5 dk önbellek). Veri değişikliği için uygulama güncellemesi GEREKMEZ.
- **TEK VERİ KAYNAĞI `app/data.json`** (16.12.2026'dan itibaren Excel değil). İçinde: `leagues.{genel,gl}.standings[{r,t,o,g,b,m,ag,yg,p,av,cup,stage}]`, `leagues.*.scorers[{n,t,g}]`, `matches[{id, fx?, d:"GG.AA.YYYY", s?, saha?, l:"genel"|"gl"|"karma", h, a, hs, as, hg:[[oyuncu,gol]], ag, yt?, tablo?}]`, `fixtures[{id,d,s,saha,l,h,a}]`, `videos`, `updated`.
  - `tablo:false` olan maçlar (14.12 ve öncesi) zaten Excel toplamlarındaydı; silinip düzeltildiklerinde tabloya dokunulmaz.
  - Sonucu girilen maç (aynı iki takım + aynı tarih ya da fx=id) uygulamada fikstürden kalkar.
- `admin/index.html` – **yönetici konsolu** (GitHub Pages: https://mertkayaft-gif.github.io/pasliga/admin/). GitHub token ile giriş (public_repo); değişiklikleri GitHub Contents API ile data.json'a commit eder, çakışmada yeniden dener. Sonuç gir/düzelt/sil (puan+gol otomatik), fikstür, puan düzeltme (+/− puan), takım/oyuncu ekle-düzelt-sil, geçmiş (commit listesi). Yardımcılar depoya collaborator olarak eklenir.
- `scripts/pasliga_data.py` – konsolla AYNI kurallar Python'da: `load/save`, `add_result`, `apply_match(d,m,±1)`, `resort`, `export_excel(d, klasör)` (4 Excel'i data.json'dan yazar; tablo görselleri bunlardan üretilir). Günlük maç kâğıdı işi bunu kullanmalı.
- `scripts/build_data.py` – ESKİ: Excel'den data.json üretir. Artık kullanma (konsol değişikliklerini siler).
- `scripts/yt_match.py`, `scripts/youtube_sync.py` – YouTube yayın başlığı → takım eşleştirme. `.github/workflows/youtube.yml` saatte bir kanalı okuyup maçlara `yt` bağlar, data.json'a `videos` yazar. Uygulama da açıkken dakikada bir kanal sayfasını (CapacitorHttp) okuyup CANLI yayınları gösterir.
- `.github/workflows/android.yml` – Capacitor 9 ile Android derlemesi. Test APK: https://github.com/mertkayaft-gif/pasliga/releases/download/test-surumu/pasliga.apk . KEYSTORE_BASE64/KEYSTORE_PASSWORD/KEY_ALIAS/KEY_PASSWORD gizli değerleri varsa imzalı `pasliga.aab` → release `play-store`. Paket adı: com.pasliga.antalya (değişmez).
- `PRIVACY.md` – Play Store gizlilik politikası.

## Kurallar
- Takım adları her yerde PUAN TABLOSUNDAKİ yazımla. Bilinen eşleşmeler: Kristal Gücü/Kristal Hotel → KRİSTAL OTEL FC; Burukhan → BURUKAN HALI YIKAMA DİNAMO ANTALYA; Avcu Empire → AVCUOĞLU EMPİRE; Kayhan Reklam Rezerve → KAYHAN REZERVE; Yüce Attelia → YÜCE ATTALLİA; La Golazo → GOLAZO FC; Waltor → VALTOR; Gebremspor → GEBREM CITY; Piranalar → PİRANA FC. Emin olunmayan adı kullanıcıya sor.
- Ligler arası (karma) maç: her takımın sonucu kendi liginin tablosuna; maç iki ligin sekmesinde de görünür.
- Sıralama: Puan ↓, Averaj ↓, Attığı gol ↓, eşitlikte önceki sıra. Ana ligde 1-12 ALTIN, 13-24 GÜMÜŞ, 25 ve sonrası BRONZ (aşamasız); Altın ve Gümüşte aşamalar ikişer: YARI FİNAL, ÇEYREK FİNAL, 1.TUR … 4.TUR. Ekstra puan sadece P'ye eklenir.
- YouTube kanalı: https://www.youtube.com/@PasligAntalya (UC7ARN4XIPTOjmKv4YlAICRA). Başlık düzeni: "PASLİGA ANTALYA TAKIM VS TAKIM".
- Push etmeden önce `git pull --rebase` (YouTube iş akışı saatte bir commit atıyor).
- Tasarım: koyu yeşil #0b5c02, yeşil #12a806, açık yeşil #7fe06a, zemin #eef8ea; Montserrat 800/900 + Inter. Değişiklikten sonra 360px genişlikte ekran görüntüsüyle kontrol et.
- Tasarım/özellik değişikliği yeni APK/AAB gerektirir (push sonrası otomatik derlenir); veri değişikliği gerektirmez.

## Açık işler (15.12.2026)
- 18.12 Cuma 21:00 "Blackjack – REZERVE": hangi rezerve takım olduğu soruldu.
- 14.12 Vızır Vızır – Kayhan Rezerve golcüleri (Şükrü, Hasan, Ömür) gol listesinde Kayhan Reklam'da kayıtlı; doğrulanacak.
- Canlı yayın algılaması: 15.12 akşamı gerçek yayında çalışmadı (telefon isteği mobil YouTube sayfası alıyordu). 16.12'de masaüstü User-Agent + mobil sayfa çözümü + /live yedeği eklendi; bir sonraki yayında doğrulanacak.
- Play Store: kullanıcı GitHub'a 4 gizli değeri ekleyecek, Play Console hesabı açacak, 12+ test kullanıcısıyla 14 gün kapalı test.
- iPhone sürümü: Apple Developer hesabı (99 $/yıl) sonrası, aynı koddan Capacitor iOS + TestFlight.
