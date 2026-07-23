# TitanTrade — Bildirim Sistemi ve Auth Temizlik Planı

Claude Code'a verilecek plan. Dört iş, ÖNERİLEN SIRAYLA. Her iş ayrı ayrı yapılıp
test edilip deploy edilecek; hepsi birden değil. Mevcut çalışan tasarım/işlevler
bozulmayacak.

================================================================
## İŞ 1 — Login Temizliği: Apple/Binance Kaldır, Tek Google Butonu
================================================================
Güncellenmiş `nexustrade_login_v2.html` dosyasında zaten yapıldı:
- Apple ve Binance ikonları kaldırıldı.
- Üç küçük yuvarlak buton yerine TEK geniş "Continue with Google" butonu.
- Üstüne ince "VEYA" ayırıcısı eklendi (email/şifre ile Google'ı ayırır).

Claude Code'un yapması:
- Yeni login dosyasını canlıdaki /login sayfasına entegre et (tasarım + işlev).
- Google butonu HÂLÂ aynı OAuth akışını tetikleyecek (kod tarafı zaten çalışıyor).
- Apple/Binance ile ilgili her şey backend ve frontend'den temizlensin
  (route'lar, env değişkenleri, varsa "yakında" kaydı). Ama varsa olmayan veriyi
  silen kodlara DOKUNMA — sadece kullanılmayan referansları temizle.

Test: /login açılıyor, email girişi çalışıyor, Google girişi çalışıyor.

================================================================
## İŞ 2 — Marka Adı: NexusTrade → TitanTrade
================================================================
(Önceki plandan, henüz yapılmadıysa.) Sadece KULLANICIYA GÖRÜNEN metinler değişir;
teknik isimler (değişken adları, URL, proje ID, koleksiyon adları) aynı kalır.
Detay için önceki "TitanTrade_Yeni_Ozellikler_Plan.md" bakılsın.

================================================================
## İŞ 3 — Mail Servisi (Resend) + Şifre Sıfırlama E-postası
================================================================
Amaç: Şifre sıfırlama maillerinin GERÇEKTEN gönderilmesi + ileride sinyal
bildirim maillerini gönderebilecek altyapı.

### Hazırlık (SEN yapacaksın)
1. https://resend.com/ üzerinden hesap aç (Google ile giriş var).
2. Dashboard > API Keys > yeni anahtar oluştur.
3. Bir domain doğrulaması yapmak istersen yap (titantrade.com gibi). YAPMAZSAN
   sadece Resend'in "onboarding@resend.dev" adresinden test maili gönderebilirsin
   — gerçek kullanıcıya göndermek için domain doğrulaması ŞART.
4. API anahtarını .env'e koy: `RESEND_API_KEY=...`
5. From adresini de .env'e: `MAIL_FROM=TitanTrade <noreply@titantrade.com>`
   (domain doğrulamadıysan `onboarding@resend.dev` kullan, sadece test için).

### Claude Code'un yapması
- Backend'e Resend SDK'sını ekle (`pip install resend` veya HTTP API kullan).
- Mevcut "şifre sıfırlama linki loga yazılıyor" akışını Resend ile gönder.
- Bir mail şablonu hazırla — sade HTML, TitanTrade markası, koyu/açık iki sürüm
  yerine evrensel okunabilir bir tasarım (bazı mail istemcileri koyu temayı bozar).
- Hata yönetimi: mail gönderilemezse kullanıcıya GENEL bir hata mesajı göster
  (token'ı veya iç detayı sızdırma). Loglara detaylı yaz.
- Şu an sadece şifre sıfırlama maili. Sinyal bildirim maili İŞ 4'te eklenecek
  ama aynı mail servisi kullanılacak — backend'de gönderici fonksiyonu tek olsun
  (`send_email(to, subject, html)` gibi).

Test: Şifremi unuttum -> email gir -> mail kutuna gerçek mail geliyor mu?
Linke tıkla, sıfırlama çalışıyor mu?

================================================================
## İŞ 4 — Telegram Bildirimleri (uygulamanın kendi botu)
================================================================
Amaç: Kullanıcılar Telegram'da TitanTrade'in botuna abone olsun, sinyaller
oraya gelsin. Web'de bildirim aç/kapa olduğu gibi Telegram için de bağlantı olsun.

### Hazırlık (SEN yapacaksın)
1. Telegram'da @BotFather'a `/newbot` yaz, yeni bir bot oluştur:
   - İsim: TitanTrade
   - Kullanıcı adı: TitanTradeBot (alınmadıysa) ya da titantrade_app_bot gibi.
2. BotFather sana bir TOKEN verir. Bunu .env'e koy: `TELEGRAM_BOT_TOKEN=...`
3. Yeni bot olduğu için ESKİ Python sinyal botunun token'ıyla KARIŞTIRMA — bu
   ayrı, yeni bir bot. Eski token tamamen ayrı bir projedeydi.

### Akış (kullanıcı tarafında)
1. Kullanıcı Ayarlar > Bildirimler > "Telegram bağla" düğmesine basar.
2. Backend bir bağlantı kodu üretir (örn. 6 haneli, 10 dk geçerli, kullanıcıya özel).
3. Kullanıcıya gösterilen link: `https://t.me/TitanTradeBot?start=<kod>`.
4. Kullanıcı linke tıklar, Telegram'da bota "/start <kod>" gönderilir.
5. Bot webhook'u kodu alır, kullanıcı UID'siyle eşler ve Telegram chat_id'sini
   Firestore'da o kullanıcının dökümanına yazar: `telegram_chat_id`.
6. Artık o kullanıcı için sinyal bildirimi geldiğinde, Telegram chat_id varsa
   sendMessage ile bildirim gönderilir.

### Claude Code'un yapması
- Backend'e `/api/telegram/link` endpoint'i (kullanıcıya kısa kod üretir).
- Telegram webhook endpoint'i (`/api/telegram/webhook`) — Telegram'a Cloud Run
  URL'i verilerek bağlanır. Gelen "/start kod" mesajlarını işler ve eşleştirir.
- Bildirim gönderici: bot job sinyali oluşturduğunda, ilgili kullanıcılar için
  varsa telegram_chat_id'ye HTTP POST ile mesaj at (Telegram Bot API'si).
- Ayarlar sayfasındaki "Telegram bildirimleri" switch'i:
  - Kapalı ise gönderme.
  - Açık ama henüz bağlanmamışsa "Bağla" durumuna düş.
- E-posta bildirim switch'i de aynı mantıkla çalışır (İŞ 3'teki gönderici
  fonksiyonunu kullanır).

### Mesaj formatı (kısa, sade)
```
🟢 TitanTrade
BTC/USDT — Yükseliş sinyali
EMA20 > SMA50 · RSI 58
$67,420 · 14:32
```
Markdown veya HTML mode; spam görünmesin diye sadeleştir.

Test: Telegram'da bota /start kod gönder -> eşleşti mi?
Bir test sinyali tetikle -> Telegram'a mesaj geldi mi?
Switch'i kapat -> bir daha gelmiyor mu?

================================================================
## ORTAK NOTLAR
================================================================
- API anahtarları (.env): RESEND_API_KEY, TELEGRAM_BOT_TOKEN, MAIL_FROM. Hepsi
  Cloud Run env / Secret Manager'da, frontend'e ASLA gitmez.
- Hata yönetimi: bildirim gönderilemezse uygulama akışı durmasın, sadece loglansın.
- Spam önleme: zaten bot tarafında "sadece sinyal değişiminde bildirim" mantığı
  vardı, o korunur. Aynı sinyal Telegram/email/dashboard'a aynı anda gider; tekrar etmez.
- Gizlilik: kullanıcıların telegram_chat_id'si bireysel verisidir; başka bir
  kullanıcıya ya da public endpoint'e sızdırılmaz.
- Etik duruş: bildirim metinlerinde "AL/SAT" gibi tavsiye kelimeleri YOK.
  "Yükseliş sinyali" / "Düşüş sinyali" / "Nötr" — bilgilendirme dili.

## SIRA
1. İŞ 1 (login temizliği) — yapıldı, sadece entegrasyon.
2. İŞ 2 (isim değişikliği) — varsa önceki plandan tamamla.
3. İŞ 3 (Resend mail + şifre sıfırlama) — altyapı.
4. İŞ 4 (Telegram bot + bildirim çoklayıcı) — son ve en büyüğü.
