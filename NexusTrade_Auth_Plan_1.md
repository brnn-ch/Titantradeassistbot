# NexusTrade — Kimlik Doğrulama (Auth) Sistemi Kurulum Planı (ONLINE/CANLI)

Bu dosya Claude Code'a verilmek üzere hazırlanmıştır. Amaç: NexusTrade
giriş/kayıt/şifre-sıfırlama frontend'ini çalışan bir FastAPI backend'ine
bağlamak ve hepsini Google Cloud / Firebase üzerinde CANLI servis olarak yayınlamak.

## Deployment Mimarisi (Online Servis)
- Frontend (index.html, statik): **Firebase Hosting**
- Backend (FastAPI, Python): **Google Cloud Run** (container)
- Veritabanı: **Firestore** (canlı). SQLite yalnızca yerel geliştirme/test için opsiyonel.
- Mail (şifre sıfırlama): SMTP veya transactional mail servisi (örn. SendGrid)

Akış: Kullanıcı Firebase Hosting'deki siteyi açar -> form/sosyal giriş istekleri
Cloud Run'daki FastAPI'ye gider -> kullanıcılar Firestore'da tutulur.

## Teknoloji Seçimleri
- Backend: FastAPI (asenkron)
- Veritabanı: Firestore (canlı), SQLite (opsiyonel yerel test)
- Giriş yöntemleri: Email+şifre, Google OAuth, Apple, Binance
- Şifre hash: bcrypt (passlib)
- Oturum: JWT (access token)
- OAuth kütüphanesi: Authlib
- Container: Docker (Cloud Run için)

## ÖNEMLİ GERÇEKLER (önce oku)
1. **Google + Email** ile başla. En kolay ve en yaygın olanlar; canlıda da en az sürtünme.
2. **Apple** "Sign in with Apple" ücretli Apple Developer hesabı ($99/yıl) gerektirir.
   Client secret bir private key'den (.p8) JWT olarak üretilir — diğerlerinden farklıdır.
   İlk sürümde butonu koy ama "yakında" durumunda bırakmak makul.
3. **Binance** standart bir herkese açık "sosyal giriş" sağlayıcısı DEĞİLDİR.
   Genelde kullanıcı kimliği için değil, kullanıcının Binance API anahtarını
   bağlaması için kullanılır. Bunu bir "giriş" gibi sunmak yanıltıcı olabilir.
   Karar: ya Binance'i "hesap bağlama" özelliği olarak ayır, ya da ilk sürümde dışarıda bırak.
4. **Firestore vs SQLite:** Cloud Run stateless çalışır; her yeniden başlatmada yerel
   disk sıfırlanabilir. Bu yüzden canlıda SQLite kullanma — kullanıcılar kaybolur.
   Firestore (veya Cloud SQL) kullan. SQLite sadece bilgisayarında test içindir.

## Önerilen Klasör Yapısı
```
nexustrade/
├── .env                  # SECRET'LAR (git'e EKLENMEZ)
├── .env.example          # boş şablon (git'e eklenir)
├── .gitignore
├── requirements.txt
├── Dockerfile            # Cloud Run için container tanımı
├── .dockerignore
├── firebase.json         # Firebase Hosting yapılandırması + rewrites
├── .firebaserc           # Firebase proje kimliği
├── main.py               # FastAPI uygulaması, route'lar
├── auth/
│   ├── __init__.py
│   ├── security.py       # şifre hash, JWT üret/doğrula
│   ├── oauth.py          # Google/Apple/Binance OAuth akışları
│   └── routes.py         # /login, /register, /reset, /auth/google ...
├── db/
│   ├── __init__.py
│   ├── firestore_db.py   # Firestore bağlantısı ve kullanıcı işlemleri
│   └── models.py         # User veri şeması (pydantic)
├── public/
│   └── index.html        # Firebase Hosting'in yayınlayacağı frontend
└── tests/
    └── test_auth.py
```

## Veritabanı: User dökümanı (Firestore "users" koleksiyonu)
Her kullanıcı bir döküman; alanlar:
- email (döküman ID olarak da kullanılabilir, unique)
- full_name
- password_hash (sosyal girişte boş olabilir)
- provider (local / google / apple / binance)
- provider_id (sosyal giriş kullanıcı kimliği)
- created_at
- reset_token (nullable), reset_token_expiry (nullable)

## Gereken Endpoint'ler
| Method | Yol | İş |
|--------|-----|----|
| POST | /api/register | Email+şifre ile kayıt (şifreyi hash'le, Firestore'a yaz) |
| POST | /api/login | Email+şifre doğrula, JWT döndür |
| POST | /api/forgot-password | Email al, reset token üret, mail gönder |
| POST | /api/reset-password | Token + yeni şifre ile güncelle |
| GET  | /auth/google | Google'a yönlendir |
| GET  | /auth/google/callback | Google'dan dönüşü işle, kullanıcı oluştur/giriş yap |
| GET  | /auth/apple, /auth/apple/callback | (sonra) |
| GET  | /auth/binance, /auth/binance/callback | (sonra / belki) |
| GET  | /healthz | Cloud Run sağlık kontrolü |

## .env.example içeriği (gerçek değerleri SEN dolduracaksın)
```
SECRET_KEY=degistir_uzun_rastgele_bir_deger
ENV=production

# Firestore: Cloud Run üzerinde otomatik kimlik (Application Default Credentials)
# Yerelde test için: GOOGLE_APPLICATION_CREDENTIALS=service-account.json
GCP_PROJECT_ID=

GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
# Canlı redirect: https://<cloud-run-veya-domain>/auth/google/callback
GOOGLE_REDIRECT_URI=https://SENIN_DOMAIN/auth/google/callback

APPLE_CLIENT_ID=
APPLE_TEAM_ID=
APPLE_KEY_ID=
APPLE_PRIVATE_KEY_PATH=

# Mail (şifre sıfırlama linki için)
SMTP_HOST=
SMTP_PORT=
SMTP_USER=
SMTP_PASS=

# Frontend'in canlı adresi (CORS + redirect sonrası dönüş için)
FRONTEND_URL=https://SENIN_PROJE.web.app
```

## Frontend'e Yapılacak Bağlamalar (tasarım DEĞİŞMEDEN)
NOT: Frontend Firebase Hosting'de, backend Cloud Run'da olduğu için istekler
backend'in tam adresine gider. İki yol var:
  (A) firebase.json'da "rewrites" ile /api ve /auth yollarını Cloud Run'a yönlendir
      (aynı domain gibi davranır, CORS derdi olmaz). ÖNERİLEN.
  (B) Frontend'de backend base URL'ini sabit yaz ve CORS'u backend'de aç.

Bağlamalar:
- Google butonu  -> `window.location.href = "/auth/google"`
- Apple butonu   -> `/auth/apple` (hazır olunca)
- Binance butonu -> `/auth/binance` (karar verilince)
- Login formu    -> fetch POST `/api/login` (alert yerine)
- Register formu -> fetch POST `/api/register`
- Reset formu    -> fetch POST `/api/forgot-password`
- "Remember Me"  -> işaretliyse JWT'yi localStorage'a, değilse sessionStorage'a koy;
  email'i hatırlatmak için email'i localStorage'da tut.
- "Forgot Password?" -> mevcut davranış (Reset sekmesini açma) korunur.

## firebase.json (rewrite örneği — A yolu)
```json
{
  "hosting": {
    "public": "public",
    "ignore": ["firebase.json", "**/.*", "**/node_modules/**"],
    "rewrites": [
      { "source": "/api/**", "run": { "serviceId": "nexustrade-backend", "region": "europe-west1" } },
      { "source": "/auth/**", "run": { "serviceId": "nexustrade-backend", "region": "europe-west1" } }
    ]
  }
}
```

## Sağlayıcı Tarafı Kurulum (SEN yapacaksın, kod değil)
### Google Cloud / Firebase (temel)
1. Firebase Console'da yeni proje oluştur (veya mevcut GCP projesini bağla)
2. Firestore'u etkinleştir (production mode)
3. Firebase CLI kur: `npm install -g firebase-tools`, sonra `firebase login`
4. gcloud CLI kur ve giriş yap

### Google OAuth
1. Google Cloud Console > APIs & Services > Credentials
2. "OAuth consent screen" doldur
3. OAuth client ID (Web application) oluştur
4. Authorized redirect URI: canlı adresin + `/auth/google/callback`
   (yerel test için ayrıca http://localhost:8000/auth/google/callback ekleyebilirsin)
5. Client ID + Secret'ı .env'e yapıştır

### Apple (sonra)
- Apple Developer hesabı, App ID + Services ID, Sign in with Apple key (.p8)

## Deploy Adımları (canlıya çıkış)
### Backend -> Cloud Run
1. Dockerfile ile imajı oluştur ve gönder:
   `gcloud run deploy nexustrade-backend --source . --region europe-west1 --allow-unauthenticated`
2. Cloud Run servis URL'ini not al
3. Firestore erişimi için Cloud Run servis hesabına gerekli rolü ver (Datastore User)

### Frontend -> Firebase Hosting
1. `firebase init hosting` (public klasörünü seç)
2. firebase.json'a yukarıdaki rewrites'ı ekle
3. `firebase deploy --only hosting`

### Bağlama
- GOOGLE_REDIRECT_URI ve FRONTEND_URL'i canlı adreslerle güncelle
- Google Console'daki redirect URI'yi canlı adresle eşitle

## Adım Adım Yapılacaklar (Claude Code için sıra)
1. Klasör yapısını, requirements.txt, Dockerfile, .gitignore'u oluştur
2. Firestore bağlantısı (db/firestore_db.py) + User şeması
3. security.py: bcrypt hash + JWT
4. Email+şifre register/login endpoint'leri + testleri (Firestore'a yazıp okuyarak)
5. Frontend'i bağla (login/register/reset fetch'leri, Remember Me) — tasarımı değiştirme
6. Google OAuth (Authlib) ekle ve test et
7. Şifre sıfırlama mail akışı
8. Dockerfile + Cloud Run ile backend deploy
9. firebase.json rewrites + Firebase Hosting ile frontend deploy
10. (Sonra) Apple
11. (Karar sonrası) Binance hesap bağlama

## Güvenlik Hatırlatmaları
- `.env`, service-account.json ve yerel db dosyaları mutlaka `.gitignore`'a.
- Şifreler asla düz metin saklanmaz, sadece bcrypt hash.
- JWT SECRET_KEY uzun ve rastgele olsun; canlıda Secret Manager kullanmayı düşün.
- Canlıda tüm trafik https; redirect URI'ler ve FRONTEND_URL gerçek domain ile.
- Firestore güvenlik kurallarını kapalı tut: kullanıcı verisine yalnızca backend erişsin,
  istemci doğrudan yazamasın.
- Daha önce paylaştığın TELEGRAM token'ını yenile (revoke et) — sinyal botu ayrı proje.
