# TitanTrade Dökümantasyonu — Kurulum Rehberi (Claude Code için)

Bu klasör, TitanTrade dökümantasyonunun **içeriğini** (Markdown dosyaları) içerir.
Bunları yayınlanabilir bir Docusaurus sitesine dönüştürmek için aşağıdaki adımları izle.

## İçerik yapısı
```
docs/
├── giris.md                         # ana giriş (slug: /)
├── kullanim/                        # Kullanım Rehberi
│   ├── _category_.json
│   ├── hesap-olusturma.md
│   ├── panel-ve-takip.md
│   ├── sinyaller-ve-bildirimler.md
│   └── haberler-ve-titan-ai.md
└── teknik/                          # Teknik Dökümantasyon
    ├── _category_.json
    ├── mimari.md
    └── api-referansi.md
```

## Claude Code için adımlar
1. Yeni bir Docusaurus projesi oluştur:
   `npx create-docusaurus@latest titantrade-docs classic`
2. Oluşan projedeki varsayılan `docs/` içeriğini SİL, bu klasördeki `docs/` ile değiştir.
3. `docusaurus.config.js` ayarları:
   - `title: 'TitanTrade'`
   - `tagline: 'AI destekli kripto piyasa asistanı'`
   - dil: `i18n` -> defaultLocale `'tr'`
   - Navbar ve footer'da "NexusTrade" YOK, "TitanTrade" olacak.
   - Tema renkleri siteyle uyumlu olsun (koyu tema, mavi/cyan aksan):
     `--ifm-color-primary: #2f6bff;` (ve koyu mod varsayılan).
4. Yerelde test et: `npm run start` -> tarayıcıda kontrol et.
5. Yayınla: `npm run build` ile statik site üret, Firebase Hosting'e deploy et
   (ör. `docs.` alt yolu ya da ayrı bir hosting target). Mevcut siteyi BOZMA.

## Tasarım notu
Docusaurus'un kendi teması yeterli; istenirse site renk paletine (koyu zemin,
#2f6bff / #38e1ff aksan, Plus Jakarta Sans + Caveat başlık) yaklaştırılabilir.
Aşırı özelleştirmeye gerek yok — okunabilirlik önceliklidir.

## İçerik notu
- İçerik, sitenin SON HALİ (Titan AI ve Haberler dahil) varsayılarak yazıldı.
- Titan AI "demo modu" olarak belgelendi; tam işlevsellik gelince ilgili not güncellenecek.
- Etik duruş (yatırım tavsiyesi verilmez) her ilgili sayfada vurgulandı; korunmalı.
