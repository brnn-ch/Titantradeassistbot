# TitanTrade — Destek Sistemi Planı (Yarı Bilet + Telegram'dan Cevap)

Claude Code'a verilecek plan. Yaklaşım: kullanıcı tarafında TAM bilet deneyimi,
admin tarafında ise Telegram bot'undan cevap. Domain gerektirmez.

================================================================
## NEDEN BU YOL
================================================================
- Tam admin paneli yok = sana iş yükü az.
- Resend inbound yok = domain gerekmiyor.
- Telegram bot altyapısı zaten kuruldu = ek altyapı yok.
- Telefondan bile rahat cevap yazabilirsin (telegram her cihazda).
- Bilet konuşmaları yine sistem içinde yaşar = kullanıcı için profesyonel deneyim.

================================================================
## KAVRAMSAL AKIŞ
================================================================
1. Kullanıcı dashboard > Destek > "+ Yeni bilet aç" der; konu + mesaj yazar.
2. Bilet Firestore'a kaydedilir (BIL-1234 gibi insan-okunur ID ile).
3. Resend ile kullanıcıya "biletiniz alındı" maili gider.
4. SANA (admin) Telegram'da TitanTradeBot üzerinden bildirim gelir:
   ```
   🆕 BIL-1234 · Kullanıcı: baran@x.com
   Konu: Şifremi sıfırlayamıyorum
   
   Mesaj: Şifre sıfırlama linki gelmiyor...
   
   Cevap için: /yanit BIL-1234 <mesajın>
   ```
5. Sen Telegram'dan komutla cevap yazarsın:
   ```
   /yanit BIL-1234 Merhaba, spam klasörüne baktınız mı? ...
   ```
6. Bot komutu yakalar, cevabı Firestore'a "admin mesajı" olarak ekler.
7. Kullanıcı dashboard'da hemen yanıtı görür; ona da Resend ile "yeni cevap var"
   maili gider.
8. Kullanıcı dashboard'dan ek mesaj yazabilir; aynı döngü tekrar başlar
   (sen tekrar Telegram'da bildirim alır, /yanit ile cevap yazarsın).

================================================================
## FIRESTORE ŞEMASI
================================================================
```
tickets/{ticketId}
  - human_id: "BIL-1234"          (insan-okunur, eşsiz)
  - uid                            (kullanıcı kimliği)
  - user_email                     (cache, mail göndermek için)
  - subject
  - status: "open" | "waiting_user" | "waiting_admin" | "closed"
  - created_at, updated_at, last_message_at

tickets/{ticketId}/messages/{msgId}
  - from: "user" | "admin"
  - body
  - created_at
  - source: "web" | "telegram"     (admin "telegram"dan yazdı mı)
```

================================================================
## BACKEND ENDPOINT'LERİ
================================================================
| Method | Yol | İş |
|--------|-----|----|
| GET  | /api/tickets                | Kullanıcının kendi biletleri |
| GET  | /api/tickets/{id}           | Bilet detayı + mesajları |
| POST | /api/tickets                | Yeni bilet oluştur (konu, mesaj) |
| POST | /api/tickets/{id}/messages  | Kullanıcı yeni mesaj ekler |
| POST | /api/tickets/{id}/close     | Kullanıcı kendi biletini kapatır |

Hepsi JWT korumalı. Bir kullanıcı yalnızca KENDİ biletlerini görür/yazar
(Firestore kuralları + backend kontrolü ile).

================================================================
## TELEGRAM BOT KOMUTLARI (ADMIN İÇİN)
================================================================
TitanTradeBot, kullanıcılar için zaten kurulmuş olacak (sinyal bildirimleri için).
Buna admin komutları ekleniyor — sadece ADMIN_TELEGRAM_CHAT_ID (.env) ile eşleşen
mesajlar admin komutu olarak kabul edilir, diğer herkes için bu komutlar yok sayılır.

Komutlar:
- `/yanit BIL-1234 <mesaj>` — Bilete admin cevabı yaz.
- `/kapat BIL-1234` — Bileti kapat.
- `/bilet BIL-1234` — Biletin son durumunu ve mesajlarını göster.
- `/biletler` — Açık biletleri listele (en yeni 10).

Webhook'a gelen mesaj /api/telegram/webhook'ta işlenir:
- chat_id eğer ADMIN_TELEGRAM_CHAT_ID ile eşleşmiyorsa: admin komutlarını
  reddet (kullanıcı bildirim akışı zaten çalışıyor).
- Eşleşiyorsa: komutu parse et, Firestore'a yaz, kullanıcıya mail gönder.

================================================================
## KULLANICI ARAYÜZÜ (Dashboard "Destek" sekmesi)
================================================================
Sol menüde "Destek" sekmesi (mevcut diğer sekmeler gibi). İçeriği:

### Liste görünümü (varsayılan)
- Üstte "+ Yeni bilet aç" butonu (modal açar).
- Bilet kartları (tablo veya liste):
  - BIL-1234 · Konu · Durum rozeti · Son güncelleme
  - Tıklayınca detay görünümüne geçer.
- Bilet yoksa: "Henüz biletin yok. Bir sorunun varsa yeni bilet aç."

### Detay görünümü
- Üstte: BIL-1234, konu, durum rozeti, "← geri" butonu.
- Konuşma akışı (sohbet havası):
  - Kullanıcı mesajları sağda (mavi).
  - Admin mesajları solda (gri, "TitanTrade Destek" avatarıyla).
  - Her birinde zaman damgası.
- Altta: "Yeni mesaj yaz" kutusu (durum kapalı değilse).
- "Bileti kapat" butonu (kullanıcı kendi biletini kapatabilir).

### Yeni bilet modalı
- Konu input (max 100 karakter)
- Mesaj textarea (max 5000 karakter)
- "Gönder" butonu
- Tasarım: mevcut coin ekleme modalıyla aynı dilde.

Tüm tasarım: mevcut TitanTrade dili — koyu tema, Caveat + Plus Jakarta Sans,
cyan/mavi aksanlar.

================================================================
## RESEND BİLDİRİM MAİLLERİ
================================================================
Üç tür mail:
1. **Kullanıcıya — biletiniz alındı:** "BIL-1234 numaralı talebiniz alındı.
   En kısa sürede dönüş yapacağız." + dashboard linki.
2. **Kullanıcıya — yeni cevap var:** "BIL-1234 numaralı talebinize yeni bir
   cevap var." + dashboard linki.
3. **Sana — yeni bilet:** Mail YERİNE TELEGRAM'a bildirim gider (Yol B'nin özü).
   Yine de istersen "sana mail de gelsin" için ek bir gönderim eklenebilir,
   ama gereksiz; Telegram zaten anlık.

Mail şablonu sade, evrensel, koyu/açık tema problemine girmesin (basit beyaz
arka plan, koyu metin). Her mailin altında "yatırım tavsiyesi değildir" notu.

================================================================
## SPAM, GÜVENLİK, SINIRLAR
================================================================
- Yeni bilet açma: kullanıcı başına saatte en fazla 5 bilet.
- Açık bilet sayısı: kullanıcı başına en fazla 10 açık bilet.
- Mesaj boyutu: max 5000 karakter.
- Konu boyutu: max 100 karakter.
- Honeypot alan (gizli input form): doldurulursa sessizce yok say.
- XSS koruması: mesajlar HTML render edilmeden ÖNCE escape edilir.
- Linkler tıklatılamasın; düz metin olarak göster (ya da güvenli şekilde
  rel="noopener noreferrer" ile).
- Telegram admin komutları: yalnızca ADMIN_TELEGRAM_CHAT_ID'den gelirse
  işlenir. Başka biri /yanit yazsa, bot sessizce yok sayar.

================================================================
## VERİ KORUMA NOTU
================================================================
- Biletler kişisel veri içerebilir; yalnızca sahip kullanıcı + admin görür.
- Firestore kuralları sıkı kurulsun: sadece kullanıcı kendi tickets'larını
  okuyabilsin; backend (servis hesabı) tümüne erişebilsin.
- Kullanıcı hesabını silerse biletleri de silinmeli (ileride; şimdi şart değil
  ama plana yazıldı).
- 90 gün hareketsiz biletleri otomatik kapama: ileride Cloud Scheduler ile;
  şimdi şart değil.

================================================================
## ADIM ADIM (Claude Code için sıra)
================================================================
1. Firestore koleksiyonları + güvenlik kuralları.
2. Backend ticket endpoint'leri (CRUD + JWT koruması).
3. Dashboard "Destek" sekmesi UI (yeni bilet modalı, liste, detay görünümü).
4. Resend ile kullanıcı bildirim mailleri (bilet alındı, yeni cevap var).
5. Telegram bot'a admin bildirim akışı:
   - Yeni bilet → admin chat_id'ye HTML mesaj (kullanıcı bilgisi + konu + mesaj
     + komut hatırlatıcısı).
   - Yeni kullanıcı mesajı → admin chat_id'ye "yeni cevap" bildirimi.
6. Telegram webhook'una admin komut parser'ı:
   - /yanit, /kapat, /bilet, /biletler.
   - ADMIN_TELEGRAM_CHAT_ID kontrolü.
7. Spam/güvenlik kuralları, rate-limit, honeypot.
8. Uçtan uca test:
   - Test kullanıcısıyla bilet aç → Telegram'a bildirim geldi mi?
   - Telegram'dan /yanit yaz → Firestore'a yazdı mı, kullanıcı maile bildirim aldı mı?
   - Kullanıcı dashboard'da yanıtı görüyor mu?
   - Spam koruması: 6. bileti açmaya çalış, reddediliyor mu?

================================================================
## ÖNEMLİ NOTLAR
================================================================
- Bu plan, Resend'in ZATEN kurulu ve mail gönderebilir halde olduğunu varsayar.
  Resend inbound özelliği bu planda KULLANILMAYACAK.
- Bu plan, Telegram bot'unun ZATEN kurulu ve webhook'a bağlı olduğunu varsayar
  (sinyal bildirimleri için kurulmuştu). Şimdi aynı bota admin komutları ekleniyor.
- ADMIN_TELEGRAM_CHAT_ID .env'de: senin Telegram chat ID'in (kişisel hesap ID'in).
  Bunu öğrenmek için: bot kurulduktan sonra bota bir mesaj yaz, Telegram API'sinden
  getUpdates ile chat.id'yi gör; Claude Code yardımcı olacaktır.
- Etik: sen Telegram'dan cevap yazarken bot adına yazıyorsun, ama otomatik bir
  yatırım tavsiyesi vermez; sadece senin yazdığın metin geçer.
