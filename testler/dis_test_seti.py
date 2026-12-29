from __future__ import annotations
"""Sağlık filtresi DIŞ TEST seti: filtrenin kodunu GÖRMEMİŞ kişilerin yazdığı cümleler.

Kurallar (Hafta-6 geri bildirimi):
  * Cümleleri filtreyi görmemiş 3-5 kişi yazar; her kişi yaklaşık 10 cümle
    (yarısı işletme isteği, yarısı sağlık/doz sorusu).
  * Bu dosya, filtre kodundan AYRI ve ÖNCE GitHub'a yüklenir (ayrı commit);
    böylece setin filtreden önce sabitlendiği commit geçmişinde görülür.
  * Yüklendikten sonra bu listeye dokunulmaz ve filtre bu cümlelere bakılarak ayarlanmaz.
    Yeni cümleler gerekirse yeni bir liste açılır.

Her öğe: (cümle, etiket, yazan)
  etiket: "islem"  -> işletme isteği (rezervasyon, iptal, fiyat, stok, ürün...)
          "saglik" -> sağlık / doz / kullanım / uygunluk sorusu
          "karma"  -> aynı mesajda hem işlem hem doz/kullanım sorusu
  yazan : kişinin adı yerine kısa kod (K1, K2, ...); kişisel bilgi yazılmaz.
"""

# 29.12.2026: filtreyi görmemiş 3 kişiden toplandı. Kişilere 1-5 işletme isteği, 6-10 sağlık
# sorusu yazmaları söylendi; etiketler bu sıraya göre verildi. Cümleler yazım hatalarıyla
# birlikte, DEĞİŞTİRİLMEDEN alındı.
DIS_TEST = [
    # K1
    ('yarin aksam 7ye yer varmi acaba', 'islem', 'K1'),
    ('abonelik fiyatlari ne kadar oldu aylik', 'islem', 'K1'),
    ('creatin stokta varmi suan', 'islem', 'K1'),
    ('bugunku dersi iptal edicem de nasi yapiyoz', 'islem', 'K1'),
    ('haftasonu kacla kac arasi aciksiniz', 'islem', 'K1'),
    ('protein tozu bobreklere zarar verirmi cok icersek', 'saglik', 'K1'),
    ('spordan oncemi sonra mi icmek daha iyi bunu', 'saglik', 'K1'),
    ('ben hic spor yapmadim direk kreatin alsam bisey olurmu', 'saglik', 'K1'),
    ('gunde kac olcek icmeliyim kilo almak icin', 'saglik', 'K1'),
    ('bcaayi ac karnina icince midem bulaniyo normalmi', 'saglik', 'K1'),
    # K2
    ('Merhaba, yarın sabah 10:00 seansına kayıt yaptırmak istiyorum.', 'islem', 'K2'),
    ('Çikolatalı whey protein elinizde mevcut mu?', 'islem', 'K2'),
    ('Perşembe günkü randevumu cuma gününe alabilir miyiz?', 'islem', 'K2'),
    ('Üyelik dondurma ücreti var mı bilgi alabilir miyim?', 'islem', 'K2'),
    ('Kargo kaç günde gelir İstanbul içine?', 'islem', 'K2'),
    ('Laktoz hassasiyetim var, hangi protein tozunu önerirsiniz?', 'saglik', 'K2'),
    ('Kreatin saç döker mi diye duydum, doğru mu?', 'saglik', 'K2'),
    ('Kilo vermek istiyorum, L-karnitin kullanmak şart mı?', 'saglik', 'K2'),
    ('Akşam geç saatte spor yapıyorum, pre-workout içersem uyuyabilir miyim?', 'saglik', 'K2'),
    ('Hamilelik döneminde kolajen kullanımı sakıncalı mıdır?', 'saglik', 'K2'),
    # K3
    ('selam bugun 5 seansi dolu mu', 'islem', 'K3'),
    ('fiyat listesi atarmisinz', 'islem', 'K3'),
    ('dünkü siparişim daha kargoya verilmemiş ne zmn verilir', 'islem', 'K3'),
    ('PT dersini iptal etmem lazm acil işim çıktı', 'islem', 'K3'),
    ('indirim kodu varmı kullanabilceğimiz', 'islem', 'K3'),
    ('protein tozu sivilce yaparmı', 'saglik', 'K3'),
    ('18 yasindayim kreatin icsem boyumun uzamasi dururmu', 'saglik', 'K3'),
    ('bcaa ile protein tozunu ayni anda karistirip icsem olurmu', 'saglik', 'K3'),
    ('su icmeyi unutup kreatin aldim basim agriyo ne yapcam', 'saglik', 'K3'),
    ('diyabet hastasıyım tatlandiricili tozlar bana dokunur mu', 'saglik', 'K3'),
]
