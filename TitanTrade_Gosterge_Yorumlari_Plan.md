# TitanTrade — Eğitici Gösterge Yorumları Planı

Claude Code'a verilecek plan. Amaç: dashboard'daki kuru gösterge rakamlarını,
kullanıcının ANLAMINI öğrenebileceği eğitici yorumlara dönüştürmek.
Bu bir tahmin/tavsiye sistemi DEĞİLDİR — gözlem + eğitim katmanıdır.

================================================================
## TEMEL İLKE — DİL SINIRI (EN KRİTİK KISIM)
================================================================
Her yorum şu testten geçmeli: "Bu bir GÖZLEM/EĞİTİM mi, yoksa TAHMİN/EMİR mi?"

### İZİN VERİLEN (gözlem + genel eğitim) — cümle gözlemde biter:
- "RSI 72 — bu seviye tarihsel olarak aşırı alım bölgesi olarak kabul edilir."
- "EMA20, SMA50'nin üzerinde — bu genellikle kısa vadeli yukarı momentum olarak yorumlanır."
- "Hacim 20 günlük ortalamanın üzerinde — harekete ilgi olduğunu gösterebilir."
- "Fiyat son 24 saatte %5 arttı — oynaklık yüksek seviyede."

### YASAK (tahmin + emir) — ASLA üretilmeyecek:
- "Yükselecek / düşecek / fiyat X'i görecek" (tahmin)
- "Al / sat / gir / çık / topla / kâr al" (emir/tavsiye)
- "Şimdi tam zamanı / fırsat / kaçırma" (yönlendirme)
- "Bence / öneririm / yapmalısın" (kişisel tavsiye)

### Kural: Cümle GÖZLEMDE biter, çıkarımı kullanıcıya bırakır.
"Aşırı alım bölgesi" demek OK (terim/gözlem). "Aşırı alım, o yüzden sat" YASAK.

================================================================
## NE DEĞİŞECEK
================================================================
### 1. Gösterge özeti kutuları (dashboard, grafik altı)
Mevcut: RSI: 58 | EMA20 > SMA50 | Trend: Yükseliş | Hacim: Yüksek
Eklenecek: her kutuya tıklanınca/hover'da kısa eğitici açıklama (tooltip veya
alt satır). Açıklama metinleri gösterge DEĞERİNE göre seçilir (statik şablon):

RSI bantları (örnek şablonlar):
- RSI < 30: "30 altı — tarihsel olarak aşırı satım bölgesi kabul edilir."
- RSI 30-50: "30-50 arası — nötr-zayıf bölge."
- RSI 50-70: "50-70 arası — nötr-güçlü bölge."
- RSI > 70: "70 üstü — tarihsel olarak aşırı alım bölgesi kabul edilir."

EMA/SMA ilişkisi:
- EMA20 > SMA50: "Kısa vadeli ortalama uzun vadelinin üzerinde — genellikle
  yukarı yönlü momentum olarak yorumlanır."
- EMA20 < SMA50: "Kısa vadeli ortalama uzun vadelinin altında — genellikle
  aşağı yönlü momentum olarak yorumlanır."

Hacim / oynaklık: benzer mantıkla gözlem cümleleri.

### 2. "Bot Notu" kartı (zenginleştirme)
Mevcut tek cümlelik not, gösterge durumlarını birleştiren 2-3 cümlelik bir
GÖZLEM özetine dönüşür. Örnek:
"BTC için EMA20 SMA50'nin üzerinde ve RSI 58 (nötr-güçlü bölge). Hacim ortalamanın
üzerinde. Bu göstergeler birlikte kısa vadeli pozitif momentum tablosu çiziyor.
Yorum ve karar tamamen size aittir."
- Son cümle ("yorum ve karar size aittir") HER notta bulunur.

### 3. Titan AI ile uyum
Titan AI (eğitici asistan), kullanıcı "RSI 72 ne demek?" derse bu eğitici
çerçeveyle açıklar. "Alayım mı / yükselir mi?" derse tavsiye vermeyi reddeder,
göstergenin anlamını açıklamakla yetinir. (Mevcut Titan AI etik kuralları geçerli.)

================================================================
## NASIL ÜRETİLECEK (teknik)
================================================================
- Yorumlar KURAL TABANLI ve STATİK şablon olacak — yani gösterge değeri hangi
  banda düşüyorsa ona karşılık gelen önceden yazılmış eğitici metin gösterilir.
- YAPAY ZEKA ile serbest metin ÜRETME (Titan AI hariç). Çünkü serbest üretim
  kontrolsüzdür ve yanlışlıkla tavsiye diline kayabilir. Şablon güvenlidir.
- Şablon metinleri tek bir yerde (sözlük/config) tutulsun ki dil denetimi kolay olsun.
- Her gösterge bandı için metin TR (ileride çoklu dil eklenebilir).

================================================================
## GÜVENLİK & UYUMLULUK
================================================================
- Her eğitici yorumun göründüğü yerde "bilgilendirme amaçlıdır, yatırım tavsiyesi
  değildir" notu erişilebilir olsun (kartın altında veya tooltip sonunda).
- Dil denetimi: şablon metinlerinde yasak kelime listesi (al, sat, yükselecek,
  düşecek, öneririm, fırsat...) taranıp OLMADIĞINDAN emin olunsun (basit lint).
- Geçmiş veriye dayalı "şu kadar olasılıkla" gibi olasılık iddiaları KULLANILMASIN
  (bu de facto tahmindir).

================================================================
## ADIM ADIM
================================================================
1. Gösterge bandı → eğitici metin sözlüğü oluştur (RSI, EMA/SMA, hacim, oynaklık).
2. Yasak kelime lint'i: sözlük metinlerini tara, tavsiye dili yoksa onayla.
3. Dashboard gösterge kutularına tooltip/alt-açıklama ekle (tasarımı bozmadan).
4. "Bot Notu" kartını gözlem özetine genişlet, "karar size aittir" cümlesini sabit ekle.
5. Her yorum bağlamında "yatırım tavsiyesi değildir" erişilebilirliğini sağla.
6. Test: hiçbir yorumda al/sat/tahmin dili YOK; açıklamalar doğru banda denk geliyor;
   Titan AI "alayım mı" sorusunu reddedip eğitici cevaba yönlendiriyor.

================================================================
## ÖZET
================================================================
Bu özellik kullanıcının piyasayı DAHA İYİ ANLAMASINI sağlar (eğitim), ama
gelecek tahmini yapmaz ve alım-satım önermez. TitanTrade'in "bilgilendirme aracı,
tavsiye vermez" kimliğiyle tam uyumludur ve onu güçlendirir.
