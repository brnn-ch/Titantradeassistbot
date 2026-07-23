# TitanTrade — AI Destekli Kripto Piyasa Asistanı

TitanTrade, kripto piyasalarını 7/24 izleyen, sinyal üreten ve kullanıcıya
**dashboard + Telegram + e-posta** ile bildirim gönderen bir piyasa-izleme
uygulamasıdır. **Alım-satım yapmaz, yatırım tavsiyesi vermez** — yalnızca
bilgilendirir. Tamamı canlıda yayında.

> **Marka notu:** Kullanıcıya görünen tüm metinler **TitanTrade**'dir. Ancak
> teknik isimler hâlâ `nexus*`'tur ve DEĞİŞTİRİLMEMELİDİR: GCP/Firebase projesi
> `nexustradebot`, Cloud Run servisi `nexustrade-backend`, job `nexustrade-bot`,
> scheduler `nexustrade-bot-30m`, JS değişkeni `NEXUS_DASHBOARD_URL`, logger
> `nexustrade.*`, repo klasörü `NexusTrade`. Bunları yeniden adlandırmak sistemi bozar.

---

## 🌐 Canlı adresler
| Ne | URL |
|----|-----|
| **Uygulama** (landing) | https://nexustradebot.web.app |
| Giriş | https://nexustradebot.web.app/login |
| Panel | https://nexustradebot.web.app/dashboard (giriş gerektirir) |
| **Uygulama (ayna)** | https://titantradebot.web.app — aynı içerik, aynı backend (hosting target `titantradebot`) |
| **Dökümantasyon** (ayrı Docusaurus sitesi) | https://titantrade-docs.web.app |
| Backend (Cloud Run, doğrudan) | https://nexustrade-backend-642764018233.europe-west1.run.app |

- **Frontend:** Firebase Hosting (`cleanUrls` açık). `/api/**` ve `/auth/**` → Cloud Run rewrites.
- **Backend:** Cloud Run servisi `nexustrade-backend` @ `europe-west1`.
- **Bot:** Cloud Run **Job** `nexustrade-bot` + Cloud Scheduler `nexustrade-bot-30m` (her 30 dk).
- **Veritabanı:** Firestore (native), `eur3`. **Proje:** `nexustradebot` (hesap: alicetinkaya12341234@gmail.com).
- **Docs sitesi** ayrı bir Firebase Hosting target'ı (`titantrade-docs`); ana siteyi etkilemez.
- **İki ayna site:** `public/` aynı anda iki hosting target'ına yayınlanır — `nexustradebot` ve
  `titantradebot` (ikisi de aynı `nexustrade-backend` Cloud Run'a rewrite eder). Tanımlar
  `firebase.json` (`hosting` dizisi) + `.firebaserc` (`targets`).

---

## ✨ Özellikler (hepsi canlıda)
1. **Kimlik doğrulama** — Email+şifre kayıt/giriş (bcrypt + JWT) ve **Google ile giriş**
   (tek "Continue with Google" butonu + "VEYA" ayırıcı). Apple/Binance sosyal giriş kaldırıldı.
2. **Şifre sıfırlama** — **Resend** ile gerçek e-posta (TitanTrade HTML şablonu).
3. **Dashboard** — gerçek-zamanlı sinyaller, takip listesi (coin ekle/çıkar modalı),
   Lightweight-Charts grafiği (canlı Binance mumları + EMA/SMA/RSI), bildirim akışı, piyasa.
4. **Sinyal botu** — watchlist birleşimini tarar, RSI/EMA/SMA/z-skoru hesaplar,
   `signals/{coin}` yazar, sinyal **değişiminde** bildirir.
5. **Bildirim çoklayıcı** — sinyal/kural tetiklenince: dashboard + (açıksa) **Telegram** + (açıksa) **e-posta**.
6. **Telegram botu** — **@TitanTradebydbot** (uygulamanın kendi botu). Ayarlar'dan "Bağla"
   → 6 haneli kod → `t.me/...?start=kod` → webhook eşleştirme → `telegram_chat_id`.
7. **Özel kural motoru** — kullanıcı uyarı kuralları oluşturur (RSI/fiyat/EMA eşikleri,
   belirli coin veya tümü). Bot **kenar-tetiklemeli** (anti-spam) değerlendirir.
8. **Dökümantasyon sitesi** — Docusaurus (Türkçe, koyu tema), `docs-site/`.
9. **Destek sistemi** — Dashboard'da "Destek" sekmesi: kullanıcı bilet açar (BIL-1234),
   konuşma akışı (sohbet baloncukları). Admin **Telegram'dan** cevaplar
   (`/yanit`, `/kapat`, `/bilet`, `/biletler` — yalnız `ADMIN_TELEGRAM_CHAT_ID`).
   Kullanıcıya "alındı"/"yeni cevap" Resend maili. Spam koruması (saatlik/açık
   limit, honeypot, XSS-escape). Bkz. `TitanTrade_Destek_Plan.md`.
10. **Eğitici gösterge yorumları** — Dashboard gösterge kutuları (RSI/EMA/Trend/Oynaklık)
    hover/tıklamada eğitici tooltip gösterir; "Bot Notu" gözlem özetine dönüşür.
    **Kural-tabanlı statik şablon** (`public/indicator-comments.json`), AI yok.
    Dil yalnızca **gözlem + eğitim** — tahmin/tavsiye İÇERMEZ; yasak-kelime lint'i
    (`tests/test_indicator_comments.py`) her metni denetler. Bkz. `TitanTrade_Gosterge_Yorumlari_Plan.md`.
11. **Titan AI (eğitici asistan — Claude API)** — Dashboard'da "Titan AI" sekmesi.
    Backend `/api/titan` (JWT) **Claude API**'ye gider (`ANTHROPIC_API_KEY`, varsayılan
    model `claude-haiku-4-5-20251001`; `TITAN_AI_MODEL` ile değişir). **Anahtar yalnız
    backend'de**, frontend'e asla gitmez. **Çift katmanlı dil sınırı:** (1) deterministik
    ön-filtre — tavsiye/tahmin kalıbı içeren mesaj API'ye GİTMEDEN sabit eğitici reddetme
    ile yanıtlanır; (2) sistem promptu Claude'a sınırı dayatır + her yanıta disclaimer eklenir.
    Backend erişilemezse frontend `indicator-comments.json`'daki **kural-tabanlı yedeğe** düşer.
    `tests/test_titan_api.py` guardrail/yapılandırma/bağlamı (gerçek API çağrısı olmadan) doğrular.

---

## 📁 Klasör yapısı
```
NexusTrade/                       (repo kökü; teknik ad, değiştirme)
├── .env / .env.example           # gizli değerler (.env git'e GİRMEZ)
├── requirements.txt / -dev.txt   # backend + bot bağımlılıkları (+pytest)
├── Dockerfile / .dockerignore / .gcloudignore
├── firebase.json / .firebaserc   # ANA site (public/) hosting + rewrites
├── config.py                     # tüm ayarlar (.env / env vars; pydantic-settings)
├── main.py                       # FastAPI app; __session cookie; / /login /dashboard yerel servis
├── conftest.py                   # testleri izole eder (test modu)
├── telegram_bot.py               # send_telegram(chat_id,text) + set_webhook
├── auth/
│   ├── security.py               # bcrypt + JWT
│   ├── deps.py                   # get_current_email (JWT bağımlılığı)
│   ├── oauth.py                  # Google OAuth (Authlib)
│   ├── email_utils.py            # send_email(to,subj,html) Resend + reset şablonu
│   └── routes.py                 # /api/register|login|forgot|reset, /auth/google[/callback]
├── db/
│   ├── models.py                 # UserRecord (watchlist, rules, telegram_chat_id, notify_*) + istek/yanıt
│   └── firestore_db.py           # Firestore + bellek-içi (yerel) kullanıcı deposu
├── data/
│   ├── store.py                  # signals/notifications/watchlist/settings/rules/telegram_links (sync Firestore) + Binance(httpx)
│   └── routes.py                 # /api/signals|watchlist|notifications|settings|rules|telegram|market|ohlcv
├── bot/
│   ├── engine.py                 # göstergeler (RSI/EMA/SMA/z) + sinyal kuralları (saf Python)
│   └── job.py                    # tarama + write_notifications (çoklayıcı) + evaluate_rules
├── public/                       # CANLI frontend (Firebase Hosting yayınlar)
│   ├── index.html                # landing  /
│   ├── login.html                # giriş/kayıt/reset  /login
│   ├── dashboard.html            # panel  /dashboard
│   └── indicator-comments.json   # eğitici gösterge yorumları (statik şablon; lint'lenir)
├── docs-site/                    # Docusaurus dökümantasyon (ayrı target'a deploy)
│   ├── docusaurus.config.js / src/css/custom.css / docs/
│   └── firebase.json (.firebaserc)  # site: titantrade-docs
├── titantrade-docs/              # docs İÇERİĞİNİN kaynağı (md dosyaları)
└── tests/                        # test_auth.py + test_tickets.py (destek) + test_indicator_comments.py (yorum lint) — 46 test
```
> Kök dizindeki `index.html`, `nexustrade_*.html`, `*_Plan*.md`, `titantrade_*.html`
> **kaynak/yedek**tir. Canlıya çıkanlar `public/`'tekilerdir.
> `docs-site/` ve `titantrade-docs/`, `.gcloudignore`/`.dockerignore`'da (backend imajına girmez).

---

## 🔌 Endpoint'ler (FastAPI)
| Method | Yol | Koruma | İş |
|--------|-----|--------|----|
| POST | `/api/register` | — | Email+şifre kayıt → JWT (+varsayılan watchlist) |
| POST | `/api/login` | — | Giriş doğrula → JWT |
| POST | `/api/forgot-password` | — | Reset token + **Resend** maili (genel cevap, token sızdırmaz) |
| POST | `/api/reset-password` | — | Token + yeni şifre |
| GET | `/auth/google` · `/auth/google/callback` | — | Google OAuth; dönüş `/login?token=` |
| GET | `/api/signals` | JWT | Watchlist coinlerinin güncel sinyalleri |
| GET·POST | `/api/watchlist` | JWT | Liste / coin ekle-çıkar `{symbol, action}` (ekle: Binance'te doğrular → 400) |
| GET | `/api/notifications` · POST `/read` | JWT | Bildirim akışı / okundu işaretle |
| GET·POST | `/api/settings` | JWT | `notify_email` / `notify_telegram` oku-yaz |
| POST | `/api/telegram/link` | JWT | 6 haneli kod + `t.me/...?start=` linki |
| POST | `/api/telegram/webhook` | secret | Telegram `/start <kod>` eşleştir + admin komutları (`/yanit /kapat /bilet /biletler`, yalnız `ADMIN_TELEGRAM_CHAT_ID`) |
| GET·POST | `/api/rules` | JWT | Kuralları listele / oluştur |
| POST | `/api/rules/delete` · `/toggle` | JWT | Kural sil / aç-kapa |
| GET·POST | `/api/tickets` | JWT | Destek biletlerini listele / yeni bilet aç (konu, mesaj, honeypot) |
| GET | `/api/tickets/{id}` | JWT | Bilet detayı + mesajları (yalnız sahibi) |
| POST | `/api/tickets/{id}/messages` · `/close` | JWT | Bilete mesaj ekle / bileti kapat |
| POST | `/api/titan` | JWT | Titan AI eğitici asistan (Claude API; guardrail + disclaimer) |
| GET | `/api/market` · `/api/ohlcv?symbol=` | public | Binance 24s piyasa / mum verisi |
| GET | `/docs` | — | Swagger |

---

## 🗄️ Firestore koleksiyonları
- `users/{email}` — `email, full_name, password_hash, provider, created_at, reset_token*,
  watchlist[], rules[], telegram_chat_id, notify_email, notify_telegram`
- `signals/{COIN}` (ör. `BTCUSDT`) — `symbol, price, rsi, ema20, sma50, zscore, signal, reason, updated_at`
- `notifications/{email}/items/{autoId}` — `coin, signal, reason, created_at, read`
  > NOT: `notifications/{email}` parent'ı alansız ("phantom"); `.stream()` görmez —
  > `collection_group("items")` veya `.list_documents()` kullan.
- `telegram_links/{code}` — `email, expires_at` (10 dk, tek kullanımlık)
- `tickets/{ticketId}` — `human_id ("BIL-1234"), uid, user_email, subject, status
  ("waiting_admin"|"waiting_user"|"closed"), created_at, updated_at, last_message_at`
  - `tickets/{ticketId}/messages/{msgId}` — `from ("user"|"admin"), body, source ("web"|"telegram"), created_at`
- **Kural** = `{id, type, coin, value, enabled, triggered[]}` (users.rules içinde).
  Tipler: `rsi_below/above`, `price_below/above` (value gerekli), `ema_above/below` (value yok).
  `coin` = sembol veya `"ALL"`. `triggered[]` = kenar-tetikleme için o an eşleşen coinler.

---

## 🔑 Ortam değişkenleri (Cloud Run + yerel `.env`)
`ENV`, `GCP_PROJECT_ID`, `SECRET_KEY`, `GOOGLE_CLIENT_ID/SECRET/REDIRECT_URI`, `FRONTEND_URL`,
`RESEND_API_KEY`, `MAIL_FROM`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `TELEGRAM_WEBHOOK_SECRET`,
`ADMIN_TELEGRAM_CHAT_ID` (destek: adminin Telegram chat ID'i; boşsa admin komutları çalışmaz),
`ANTHROPIC_API_KEY` (Titan AI; **yalnız backend**, frontend'e gitmez), `TITAN_AI_MODEL` (varsayılan `claude-haiku-4-5-20251001`).
> Hepsi backend'de; **frontend'e asla gitmez**. Bot Job'ında da mail+telegram env'leri tanımlı.
> `.env.example` şablon; gerçek değerler `.env`'de (git-ignored).

---

## 🧪 Yerelde çalıştırma
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000   # http://localhost:8000
.\.venv\Scripts\python.exe -m pytest -q                               # 46 test
```
- `GCP_PROJECT_ID` boşken kullanıcı deposu **bellek-içi** (veri restart'ta silinir). Veri uçları
  (signals/rules vb.) yine de ADC ile **gerçek Firestore**'a bağlanır (yerelde `nexustradebot`).
- **Bot'u yerel çalıştır:** `GCP_PROJECT_ID=nexustradebot python -m bot.job` (Binance + Firestore, ADC).
- `conftest.py` testlerde Google/Resend/Telegram'ı boşaltır (gerçek çağrı yapılmaz).

---

## 🚀 Yeniden deploy (kod değişince)
> Windows: PowerShell'de önce PATH'i tazele:
> `$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine")+";"+[Environment]::GetEnvironmentVariable("Path","User")`
> ve repo kökünde ol (`Set-Location 'C:\Users\baran\Desktop\NexusTrade'`).

```powershell
# Backend (env'ler --set/--update vermezsen KORUNUR)
gcloud run deploy nexustrade-backend --source . --region europe-west1 --allow-unauthenticated --project nexustradebot --quiet
# Bot job
gcloud run jobs deploy nexustrade-bot --source . --region europe-west1 --project nexustradebot --command python --args="-m,bot.job" --quiet
# Frontend — kökten çalıştır. İki ayna site var (hosting target'ları):
firebase deploy --only hosting:nexustradebot --project nexustradebot --non-interactive   # ana site
firebase deploy --only hosting:titantradebot --project nexustradebot --non-interactive   # ayna site
# (target'sız "firebase deploy --only hosting" İKİSİNİ BİRDEN yayınlar — aynı public/ içeriği)
# Firestore güvenlik kuralları (firestore.rules — istemciye kapalı; backend Admin SDK etkilenmez)
firebase deploy --only firestore:rules --project nexustradebot --non-interactive
# Destek admin: chat ID'yi BACKEND servisine ekle (getUpdates ile öğren; bot job'a gerekmez)
gcloud run services update nexustrade-backend --region europe-west1 --project nexustradebot --update-env-vars ADMIN_TELEGRAM_CHAT_ID=123456789
# Docs sitesi (AYRI target; ana siteye dokunmaz) — docs-site/ İÇİNDEN çalıştır
cd docs-site; npm run build; firebase deploy --only hosting --project nexustradebot
# Env güncelle / botu elle tetikle
gcloud run services update nexustrade-backend --region europe-west1 --project nexustradebot --update-env-vars KEY=VALUE
gcloud run jobs execute nexustrade-bot --region europe-west1 --project nexustradebot
gcloud scheduler jobs run nexustrade-bot-30m --location europe-west1 --project nexustradebot
```

---

## ⚙️ Önemli kurulum/davranış notları & GOTCHA'lar
- **Google `__session` çerezi:** Firebase Hosting `__session` dışındaki tüm `Set-Cookie`'leri
  siler. Authlib OAuth state çerezi bu yüzden `main.py`'de `SessionMiddleware(session_cookie="__session")`.
  Yoksa Google dönüşünde `mismatching_state`. (Çözüldü.)
- **Telegram HTML-escape:** Bildirim mesajında `parse_mode=HTML`; sinyal gerekçesindeki
  `EMA20 < SMA50`'deki `<` HTML'i bozar → dinamik içerik `html.escape`'lenir. (Çözüldü.)
- **Cloud Scheduler → Job:** Scheduler servis-ajanına (`service-642764018233@gcp-sa-cloudscheduler...`)
  hedef SA üzerinde `roles/iam.serviceAccountTokenCreator` gerekir; yoksa tetik sessizce başarısız. (Verildi.)
- **Resend domain kısıtı:** Doğrulanmamış `onboarding@resend.dev` SADECE Resend hesap sahibinin
  e-postasına teslim eder (= **alicetinkaya12341234@gmail.com**). Herkese mail için domain doğrula
  → sadece `MAIL_FROM` değiştir (kod değişmez).
- **Binance OHLCV** `httpx` ile doğrudan REST'ten (ccxt/pandas_ta YOK; bu sandbox'ta ccxt'nin
  async DNS'i çözemiyordu). API anahtarı gerekmez.
- **Docusaurus:** `create-docusaurus` interaktif "JS/TS" sorusuna takılır → `--javascript --skip-install`
  sonra `npm install --prefix docs-site`.
- **`/healthz` 404:** Google altyapısı yakalıyor (kozmetik); uygulama sağlıklı.
- **Loglar:** `gcloud run services logs read nexustrade-backend --region europe-west1 --project nexustradebot --limit 50`

---

## 🛡️ Güvenlik
- Şifreler yalnız **bcrypt hash**. JWT `SECRET_KEY` ile imzalı. Tüm gizliler backend env'inde.
- Webhook secret doğrulamalı; `telegram_chat_id` bireysel veri, sızdırılmaz.
- Firestore kuralları istemciye **tamamen kapalı** (`firestore.rules`: `allow read,write: if false`);
  tüm erişim backend Admin SDK üzerinden. Deploy: `firebase deploy --only firestore:rules`. ✅
- Destek biletleri: kullanıcı yalnız kendi biletini görür/yazar (backend kontrolü);
  admin komutları yalnız `ADMIN_TELEGRAM_CHAT_ID`'den; mesajlar XSS'e karşı escape edilir; honeypot + rate-limit.
- **Yapılacak:** `SECRET_KEY` + secret'ları **Secret Manager**'a taşı; bütçe alarmı; rate-limit.

---

## 🚀 Sıradaki adımlar (öneri)
1. **Custom domain** (örn. titantrade.com) → Firebase Hosting + Resend domain doğrulama
   (gerçek kullanıcılara mail) + Google redirect URI/`FRONTEND_URL` güncelle.
2. **Secret Manager** + Firestore güvenlik kuralları + rate limiting.
3. **Tarayıcı bildirimleri** switch'ini gerçeğe bağla (şu an görsel).
4. (İleride) Apple ile giriş (ücretli Apple Developer), Binance "hesap bağlama".

---

## 📌 Genel durum
Dört "bildirim planı" işi (login temizliği, TitanTrade markası, Resend mail, Telegram bot)
+ özel kural motoru + dökümantasyon sitesi **tamamlandı ve canlıda**. Kalıcı teknik
ayrıntılar Claude'un proje hafızasında (`deployment-targets.md`) da kayıtlı.
