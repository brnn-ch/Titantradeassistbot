# NexusTrade — Sinyal Botu Kurulum Planı (Web Entegrasyonu)

Bu dosya Claude Code'a verilmek üzere hazırlanmıştır. Amaç: mevcut Telegram
sinyal botunu, web uygulamasıyla entegre çalışan, Firestore'a yazan, bulutta
periyodik çalışan bir sinyal motoruna dönüştürmek.

## Mevcut Durum (eldeki referans)
- Eski bot: Python, ccxt + pandas + pandas_ta ile Binance'ten OHLCV çekiyor,
  RSI/EMA20/SMA50/MACD + Z-skoru hesaplıyor, sinyal üretip Telegram'a atıyordu.
- Sinyal mantığı (referans alınacak):
  - |Z-skoru| > 3  -> NÖTR (anomali koruması)
  - EMA20 > SMA50 ve RSI < 70 -> YÜKSELİŞ
  - EMA20 < SMA50 ve RSI > 30 -> DÜŞÜŞ
  - diğer -> NÖTR
- Web tarafı: FastAPI (Cloud Run) + Firestore + Firebase Hosting, auth çalışıyor.
- Dashboard hazır ve canlı; şu an sahte veriyle dolu.

## Mimari Kararlar
- **Çalışma şekli:** Cloud Scheduler her 30 dk'da bir Cloud Run Job'ı tetikler.
  Sürekli servis DEĞİL (maliyet + gereksiz). Job uyanır, tarar, yazar, biter.
- **Sinyal üretimi (HİBRİT):** Bot, tüm kullanıcıların takip listelerinin
  BİRLEŞİK kümesini çıkarır, her coini BİR KEZ analiz eder (verimli).
  Sonuçlar coin bazlı yazılır; dashboard her kullanıcıya KENDİ listesindekileri gösterir.
- **Bildirim:** Şimdilik yalnızca dashboard (Firestore'dan okunur).
  E-posta/Telegram sonraki faz.

## Firestore Koleksiyonları (yeni)
```
users/{uid}
  - watchlist: ["BTC/USDT", "ETH/USDT", ...]   # kullanıcının takip listesi
  - rules: [ {id, type, params, enabled}, ... ] # bildirim kuralları (sonraki faz)

signals/{coin}            # coin bazlı en güncel analiz (ör. "BTCUSDT")
  - symbol, price, rsi, ema20, sma50, zscore
  - signal: "YÜKSELİŞ" | "DÜŞÜŞ" | "NÖTR"
  - reason: "EMA20 > SMA50, RSI 58"
  - updated_at

notifications/{uid}/items/{autoId}   # kullanıcıya gösterilecek bildirim akışı
  - coin, signal, reason, created_at, read: false
  # yalnızca kullanıcının watchlist'indeki coinde DURUM DEĞİŞİNCE oluşturulur
```

## Bot Job Akışı (her 30 dk)
1. Firestore'dan tüm users -> watchlist'leri topla -> benzersiz coin kümesi (S).
2. Boşsa çık. Doluysa S içindeki her coin için (semaforla, eşzamanlı):
   - Binance'ten OHLCV çek (1h, ~100 mum) — ccxt, API ANAHTARI GEREKMEZ (public veri).
   - RSI14, EMA20, SMA50, Z-skoru hesapla.
   - Sinyali üret (yukarıdaki kurallar).
   - signals/{coin} dökümanını güncelle (price, göstergeler, signal, reason, updated_at).
3. Durum değişimi tespiti: signals/{coin} önceki signal != yeni signal ise,
   o coini watchlist'inde tutan HER kullanıcı için notifications/{uid}/items'a kayıt ekle.
   (Spam önleme: sadece DEĞİŞİMDE bildirim, her taramada değil.)
4. Logla, bitir.

## Backend Endpoint'leri (FastAPI'ye eklenecek)
| Method | Yol | İş |
|--------|-----|----|
| GET  | /api/signals          | Giriş yapan kullanıcının watchlist'indeki coinlerin güncel sinyalleri |
| GET  | /api/notifications    | Kullanıcının bildirim akışı (son N kayıt) |
| POST | /api/notifications/read | Bildirimleri okundu işaretle |
| GET  | /api/watchlist        | Kullanıcının takip listesi |
| POST | /api/watchlist        | Coin ekle/çıkar |
| GET  | /api/market           | Genel piyasa (popüler coinler) — Piyasa sekmesi için |
| GET  | /api/ohlcv?symbol=    | Grafik için mum verisi (Binance proxy ya da doğrudan) |
- Hepsi JWT korumalı (kullanıcıya özel). /api/market herkese açık olabilir.

## Dashboard Bağlama (mevcut tasarımı KORUYARAK)
Şu an sahte veri üreten JS yerine gerçek fetch'ler:
- Panel özet kartları -> /api/signals + /api/notifications özetinden say.
- Grafik (Lightweight Charts) -> /api/ohlcv?symbol=SEÇİLİ_COIN ile gerçek mumlar.
- Sinyal hapı + gösterge özeti -> /api/signals içindeki ilgili coin.
- "Son bildirimler" + bildirim paneli -> /api/notifications.
- "Sinyaller" sekmesi -> /api/notifications (tüm geçmiş).
- "Takip Listem" -> /api/watchlist (switch'ler coin ekle/çıkar veya bildirim aç/kapa).
- "Piyasa" -> /api/market.
- Tasarımı, animasyonları, toggle'ları, bölüm geçişlerini DEĞİŞTİRME; yalnızca
  veri kaynağını sahteden gerçeğe çevir.

## Deploy
- Bot: Dockerfile (mevcut requirements + ccxt/pandas/pandas_ta) -> Cloud Run Job
  `gcloud run jobs deploy nexustrade-bot --source . --region europe-west1`
- Cloud Scheduler: 30 dk'da bir job'ı tetikleyen cron (*/30 * * * *).
- Bot Firestore'a yazabilmek için Cloud Run servis hesabına Datastore User rolü.

## Adım Adım (Claude Code için sıra)
1. Firestore şemasını kur (users.watchlist alanı dahil; yeni kullanıcıya
   varsayılan watchlist ata, ör. BTC/ETH/SOL).
2. Bot job kodu: eski sinyal mantığını taşı, Firestore'a yaz (Telegram'ı çıkar).
   Önce YEREL test: birkaç coin için elle çalıştır, Firestore'a doğru yazıyor mu?
3. Backend endpoint'lerini ekle (/api/signals, /notifications, /watchlist, /market, /ohlcv).
4. Dashboard'daki sahte JS'i gerçek fetch'lerle değiştir (tasarımı bozmadan).
5. Bot'u Cloud Run Job olarak deploy et + Cloud Scheduler kur.
6. Uçtan uca test: bir coini takibe al, botu tetikle, dashboard'da sinyal/bildirim çıkıyor mu?

## Önemli Notlar / Etik
- Bot alım-satım YAPMAZ. Yalnızca veri çeker, analiz eder, bildirir.
- Binance public OHLCV verisi için API anahtarı GEREKMEZ; anahtar koymaya gerek yok.
- "Yatırım tavsiyesi değildir" duruşu korunur; sinyaller bilgilendirme amaçlıdır.
- Rate limit: Binance'i çok sık çağırmamak için semafor + 30 dk aralık yeterli.
- Eski botun Telegram token'ı bu projede KULLANILMAYACAK (ayrı/eski sistem).
