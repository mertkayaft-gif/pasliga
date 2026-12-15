# Pasliga Antalya

Pasliga Antalya halı saha liginin telefon uygulaması: puan durumu, gol krallığı, fikstür, maç sonuçları, takım ve oyuncu sayfaları.

- `app/` – uygulamanın kendisi (`index.html`, `logo.png`) ve her gün güncellenen veri (`data.json`)
- `scripts/build_data.py` – Excel tablolarından `data.json` üretir

## Android test sürümü
Her değişiklikte GitHub Actions bir test APK'sı derler: **Actions → Android test sürümü → son çalışma → Artifacts → pasliga-test-apk**.
