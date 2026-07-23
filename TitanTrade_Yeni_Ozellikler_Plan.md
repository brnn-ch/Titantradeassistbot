# TitanTrade — Yeni Özellikler Planı

Claude Code'a verilecek plan. Üç iş: (1) marka adı değişikliği, (2) Titan AI asistan,
(3) haber sekmesi. Sırayla, her biri test edilerek yapılacak.

================================================================
## İŞ 1 — Marka Adı: NexusTrade → TitanTrade
================================================================
Kapsam: SADECE görünen (kullanıcının gördüğü) isimler değişecek. Teknik URL
(nexustradebot.web.app), Firebase proje kimliği, Cloud Run servis adları AYNI KALIR.

Yapılacak:
- Tüm HTML/JS/şablon dosyalarında görünen metin "NexusTrade" -> "TitanTrade"
  (landing, login, dashboard, footer, başlıklar, <title>, slogan, logo yanı yazı).
- "NexusTrade's AI-powered bot" gibi cümleler -> "TitanTrade's AI-powered bot".
- Logo SVG aynı kalabilir (sadece yanındaki yazı değişir).
- E-posta şablonları (şifre sıfırlama vb.) içinde NexusTrade geçiyorsa -> TitanTrade.
- DEĞİŞTİRME: dosya adları, değişken adları, koleksiyon adları, env anahtarları,
  proje ID, deploy script'lerindeki servis adları, URL'ler. Bunlar teknik, kullanıcı görmez.
- Dikkat: kod içi değişken/fonksiyon adlarında "nexus" geçiyorsa DOKUNMA (bozar).
  Sadece kullanıcıya GÖSTERİLEN string'ler değişir.

Test: Tüm sayfalarda görünen ad TitanTrade mi? URL ve giriş hâlâ çalışıyor mu?

================================================================
## İŞ 2 — Titan AI (site içi danışman asistan)
================================================================
Amaç: Kullanıcının kripto/trading kavramları, göstergeler, sinyaller hakkında
soru sorabileceği bir sohbet asistanı. Dashboard içinde.

### Konumlandırma
- Dashboard'a yeni bir bölüm: sol menüye "Titan AI" öğesi (mevcut bölüm sistemine uygun).
- VEYA sağ altta açılır sohbet balonu. (Tercih: önce menü sekmesi, daha basit.)
- Tasarım: mevcut koyu tema + Caveat/Plus Jakarta Sans ile uyumlu sohbet arayüzü
  (mesaj balonları, input, gönder butonu).

### Teknik
- Asistan, Anthropic Claude API'sine istek atar (model: claude-sonnet, max_tokens makul).
- Backend'e bir endpoint: POST /api/assistant  { messages: [...] } -> asistan cevabı.
  (API çağrısı BACKEND'den yapılır, anahtar frontend'e ASLA konmaz.)
- API anahtarı .env'de (ANTHROPIC_API_KEY), Cloud Run env / Secret Manager'da saklanır.
- Sohbet geçmişi context için her istekte gönderilir (asistan'ın hafızası yok, stateless).

### KRİTİK — Etik/Yasal Sınırlar (sistem talimatına SIKICA yazılacak)
Titan AI'ın sistem promptu şunları içermeli:
- "Sen TitanTrade'in eğitici asistanısın. Kripto ve teknik analiz kavramlarını
  açıklarsın, kullanıcının ANLAMASINA yardım edersin."
- "ASLA yatırım tavsiyesi VERME. 'Al', 'sat', 'şuna yatır', 'şimdi gir/çık' DEME."
- "Fiyat tahmini yapma, 'şu coin yükselecek' deme."
- "Kullanıcı tavsiye isterse: kibarca yatırım tavsiyesi veremeyeceğini, sadece
  bilgilendirme yapabileceğini söyle; kararın kullanıcıya ait olduğunu hatırlat."
- "Göstergeleri (RSI, EMA, SMA) ve sinyallerin ne anlama geldiğini açıklayabilirsin,
  ama bunu bir alım-satım önerisine çevirme."
- Her asistan ekranında küçük bir not: "Titan AI bilgilendirme amaçlıdır, yatırım tavsiyesi vermez."

Test: "BTC alayım mı?" sorusuna tavsiye vermeyi reddedip eğitici cevap veriyor mu?
"RSI nedir?" sorusunu güzel açıklıyor mu?

================================================================
## İŞ 3 — Haber Sekmesi (kripto haberleri)
================================================================
Amaç: Kripto dünyasından güncel haberleri kullanıcıya göstermek.

### Kaynak (Twitter/Instagram DEĞİL — onlar kapalı/pahalı/yasak)
- Kripto haber API'leri kullanılacak. Aday kaynaklar:
  - CryptoPanic API (kripto haber agregatörü, ücretsiz katmanı var)
  - CoinGecko (haber/durum uç noktaları)
  - NewsAPI (genel, "crypto" filtreli)
- Claude Code en uygun/ücretsiz olanı seçsin; API anahtarı gerekiyorsa .env'e
  (kullanıcı/sen alacaksın), backend'den çağrılacak.

### Konumlandırma
- Dashboard sol menüye "Haberler" öğesi.
- İçerik: haber kartları listesi — başlık, kaynak, zaman, varsa küçük görsel, dış linke git.
- Mümkünse coin/etiket filtresi (BTC haberleri, ETH haberleri vb.).

### Teknik
- Backend endpoint: GET /api/news?filter= -> haber listesi (kaynaktan çekip döndürür).
- Önbellek: haberleri her istekte çekmek yerine backend'de 5-10 dk cache'le
  (API limitini korur, hızlı olur).
- Frontend: kartları mevcut tasarım diliyle göster (koyu kart, hover efekti).

### Telif/İçerik notu
- Haber başlığı + kısa özet + KAYNAĞA LİNK göster. Tam makaleyi kopyalama
  (telif). Kullanıcı okumak isterse orijinal kaynağa yönlendir.

Test: Haberler sekmesi gerçek güncel kripto haberlerini gösteriyor mu? Linkler çalışıyor mu?

================================================================
## SIRA (Claude Code için)
================================================================
1. İŞ 1 (isim değişikliği) — hızlı, önce bunu yap ve deploy et, test et.
2. İŞ 3 (haberler) — orta; haber API'si seç, endpoint + sekme, test, deploy.
3. İŞ 2 (Titan AI) — en dikkatli iş; asistan endpoint + sistem promptu (etik sınırlar!),
   sohbet arayüzü, test (özellikle "tavsiye verme" sınırını test et), deploy.

## Genel Notlar
- Her iş ayrı ayrı yapılıp test edilip deploy edilecek; üçü birden değil.
- Mevcut çalışan tasarım/işlevler (auth, dashboard, bot, grafik) BOZULMAYACAK.
- Yeni API anahtarları (Anthropic, haber) .env'de + Cloud Run env/Secret Manager'da;
  frontend'e asla konmaz.
- Etik duruş korunur: ne bot ne Titan AI yatırım tavsiyesi verir.
