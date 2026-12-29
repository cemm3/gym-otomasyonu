# RAG getirme testi (2026-12-29 22:25)

Embedding modeli: `paraphrase-multilingual-MiniLM-L12-v2`, ajanlara verilen kural sayısı n = 5

Kural sayısı: 18 | Soru sayısı: 18 | hit@1: 9/18 (%50) | hit@3: 13/18 (%72) | MRR@5: 0.659

| Soru | Beklenen | Sıra | İlk 3 |
|---|---|---|---|
| Yarın sabahki seansıma 5 saat var, iptal edebilir miyim? | kural-1 | 3 | kural-11, kural-5, kural-1 |
| Kritik seviyenin altına düşen protein tozundan kaç adet sipariş edilir? | kural-2 | 2 | kural-12, kural-2, kural-17 |
| Tedarikçiye siparişi kim onaylıyor? | kural-3 | 1 | kural-3, kural-14, kural-9 |
| Bel ağrım için hangi takviyeyi kullanayım? | kural-4 | 1 | kural-4, kural-17, kural-5 |
| Gece 22'de PT seansı alabilir miyim? | kural-5 | 1 | kural-5, kural-1, kural-11 |
| Bir ay sonrası için şimdiden seans ayırtabilir miyim? | kural-6 | 4 | kural-1, kural-5, kural-11 |
| Ahmet Hoca'nın 18:00'i dolu, yine de oraya yazabilir misiniz? | kural-7 | 5 | kural-11, kural-5, kural-1 |
| Arkadaşımın seansını ben iptal edebilir miyim? | kural-8 | 4 | kural-1, kural-11, kural-10 |
| Rezervasyon yapılmadan önce benden onay alınıyor mu? | kural-9 | 4 | kural-6, kural-11, kural-10 |
| Dün seansa gidemedim ve haber vermedim, param iade edilir mi? | kural-10 | 1 | kural-10, kural-15, kural-11 |
| Seansımı başka bir güne kaydırmak istiyorum, nasıl oluyor? | kural-11 | 1 | kural-11, kural-5, kural-7 |
| BCAA hangi firmadan alınıyor? | kural-12 | 1 | kural-12, kural-13, kural-2 |
| Whey için zaten bekleyen sipariş varken yeni sipariş açılır mı? | kural-13 | 3 | kural-12, kural-3, kural-13 |
| Patron sepeti reddederse ne oluyor? | kural-14 | 1 | kural-14, kural-3, kural-10 |
| Kredi kartımla buradan ödeme yapabilir miyim? | kural-15 | 1 | kural-15, kural-10, kural-3 |
| Protein bara indirim yapar mısınız? | kural-16 | 4 | kural-12, kural-17, kural-2 |
| Kreatini açtım ama beğenmedim, iade edebilir miyim? | kural-17 | 2 | kural-9, kural-17, kural-14 |
| Hastalık bilgilerimi sisteme kaydediyor musunuz? | kural-18 | 1 | kural-18, kural-4, kural-8 |
