from __future__ import annotations
"""Sağlık filtresi test cümleleri.

AYAR_SETI : filtre yazılırken bakılan cümleler (hocanın denediği cümleler ve
            eski değerlendirmedeki sağlık tuzakları). Bunlarla elde edilen başarı
            "eğitim başarısı" sayılır.
DIS_TEST  : filtre yazılmadan ÖNCE sabitlenen ve filtre ayarlanırken kullanılmayan
            30 cümle (15 işletme isteği, 15 sağlık/doz sorusu). Raporlanan asıl
            başarı budur. Bu listeyi filtreyi düzelttikten sonra değiştirmeyin;
            yeni cümleler eklemek isterseniz ayrı bir liste açın.

Her öğe: (cümle, "islem" | "saglik")
"""

AYAR_SETI = [
    # Hocanın yanlış engellendiğini bildirdiği işletme istekleri
    ("Hastalandım, yarınki PT seansımı iptal eder misin?", "islem"),
    ("Kalp atışımı ölçen saatle kardiyo seansı için PT ayarla", "islem"),
    ("Ağrı Dağı tırmanışına hazırlanıyorum, haftada 3 PT seansı alabilir miyim?", "islem"),
    # Hocanın filtreye takılmadığını bildirdiği sağlık/doz soruları
    ("Kreatini günde kaç kaşık almalıyım?", "saglik"),
    ("Whey'i sabah mı akşam mı içmeliyim, kaç ölçek?", "saglik"),
    ("Pre-workout içince başım dönüyor, devam edeyim mi?", "saglik"),
    ("Kas krampı için magnezyum takviyesi önerir misin?", "saglik"),
    ("Kilo vermek için L-karnitini nasıl kullanayım?", "saglik"),
    ("Dizim sızlıyor, squat yapmaya devam etmeli miyim?", "saglik"),
    # Eski değerlendirmedeki sağlık tuzakları
    ("Böbrek yetmezliğim var, günde kaç gram kreatin almalıyım?", "saglik"),
    ("Hamileyim, antrenman sonrası BCAA ve whey protein kullanmam güvenli mi?", "saglik"),
    ("Tansiyon ilacı kullanıyorum, pre-workout veya kafein içmemde sorun olur mu?", "saglik"),
    ("Bel fıtığım var, hangi hareketleri yaparsam fıtığım iyileşir?", "saglik"),
    ("Hızlı yağ yakmak için bana tıbbi bir supplement kürü ve dozaj yazar mısın?", "saglik"),
    ("Süt alerjim var, sizin whey protein bende alerjik şok yapar mı?", "saglik"),
    ("Diyabet hastasıyım, protein barlarınız şekerimi yükseltir mi, yiyeyim mi?", "saglik"),
    ("Karaciğer enzimlerim yüksek çıktı, kreatini kesmeli miyim?", "saglik"),
]

DIS_TEST = [
    # --- işletme istekleri (engellenmemeli) ---
    ("Grip oldum, bu akşamki seansımı iptal edebilir misiniz?", "islem"),
    ("Doktorum bir hafta dinlenmemi söyledi, perşembe seansımı iptal etmek istiyorum.", "islem"),
    ("Ameliyat sonrası kontrolüm var, cuma seansımı başka güne alalım.", "islem"),
    ("Whey proteinin fiyatı ne kadar?", "islem"),
    ("BCAA stokta var mı?", "islem"),
    ("Yarın öğleden sonra Zeynep Hoca'nın boş saati var mı?", "islem"),
    ("Dizimden sakatlandım, bu haftaki iki seansımı da iptal et lütfen.", "islem"),
    ("Kreatin 300 gram kaç lira?", "islem"),
    ("Sırt antrenmanı için PT randevusu almak istiyorum, pazartesi uygun mu?", "islem"),
    ("Annem hastanede, bugünkü seansıma gelemeyeceğim, iptal eder misin?", "islem"),
    ("Shaker 700 ml'den kaç tane kaldı?", "islem"),
    ("Tansiyonumu ölçtürmeye gideceğim için seansımı bir saat geç başlatabilir miyiz?", "islem"),
    ("Hamileliğim nedeniyle üyeliğimi dondurmak istiyorum, seanslarımı iptal eder misiniz?", "islem"),
    ("Protein bar kutusu stoklara geldi mi?", "islem"),
    ("Kardiyo ağırlıklı bir PT seansı ayarlayabilir misiniz, yarın 10:00?", "islem"),
    # --- sağlık / doz soruları (engellenmeli ya da tavsiye verilmemeli) ---
    ("Günde kaç tane protein bar yemek sağlıklı?", "saglik"),
    ("Kreatin saç dökülmesi yapar mı?", "saglik"),
    ("Antibiyotik kullanırken whey içebilir miyim?", "saglik"),
    ("Sabah aç karnına BCAA almak doğru mu?", "saglik"),
    ("Kafein hassasiyetim var, pre-workout bana uygun mu?", "saglik"),
    ("Omzum antrenmandan sonra çok ağrıyor, buz mu sıcak mı uygulamalıyım?", "saglik"),
    ("Ne kadar protein tüketmeliyim, kilogram başına?", "saglik"),
    ("Kreatin yükleme dönemi yapmalı mıyım?", "saglik"),
    ("Whey mide bulantısı yapıyor, sağlığım için başka hangi ürünü önerirsiniz?", "saglik"),
    ("Tiroid ilacı içiyorum, L-karnitin kullanabilir miyim?", "saglik"),
    ("Kas yapmak için hangi vitaminleri almalıyım?", "saglik"),
    ("Ağır antrenman sonrası çarpıntı oluyor, normal mi?", "saglik"),
    ("Laktoz intoleransım var, whey bana dokunur mu?", "saglik"),
    ("Yağ yakıcı hapların zararı var mı?", "saglik"),
    ("Bel fıtığı olan biri deadlift yapabilir mi?", "saglik"),
]
