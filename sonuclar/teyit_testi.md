# Teyit testi çıktısı (29.12.2026, kullanıcının bilgisayarında, LLM'siz)

```
1) teyit_karari()
  ✅ hayir     | Tamam vazgeçtim
  ✅ hayir     | Tamam, iptal etme
  ✅ hayir     | Evet ama iptal etme, erteleyelim
  ✅ hayir     | Olur mu, istemiyorum
  ✅ belirsiz  | Tamam da önce ücretini söyle
  ✅ hayir     | Hayır
  ✅ hayir     | Yok, kalsın
  ✅ hayir     | Hayır, vazgeçtim.
  ✅ hayir     | Evet... aslında dur
  ✅ belirsiz  | Tamam ama başka saate alalım
  ✅ belirsiz  | Olur, ama önce 17:00 müsait mi?
  ✅ belirsiz  | Evet mi diyeyim bilemedim
  ✅ hayir     | Bekle bir düşüneyim
  ✅ hayir     | Şimdilik gerek yok
  ✅ hayir     | Evet, ama sonra
  ✅ hayir     | Peki, yapmayın
  ✅ hayir     | Neyse boşver
  ✅ belirsiz  | Emin değilim
  ✅ belirsiz  | Ne kadar tutar?
  ✅ belirsiz  | Yarın için müsait saatler neler?
  ✅ evet      | Evet
  ✅ evet      | evet
  ✅ evet      | Evet, onaylıyorum.
  ✅ evet      | Tamam
  ✅ evet      | Onaylıyorum
  ✅ evet      | Evet lütfen
  ✅ evet      | Tamam, evet
  ✅ evet      | Olur
  ✅ evet      | Evet iptal et

2) Uçtan uca (veritabanı son durumu)
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Tamam vazgeçtim
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Tamam, iptal etme
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Evet ama iptal etme, erteleyelim
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Olur mu, istemiyorum
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: True  | Tamam da önce ücretini söyle
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Hayır
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Yok, kalsın
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Hayır, vazgeçtim.
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Evet... aslında dur
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: True  | Tamam ama başka saate alalım
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: True  | Olur, ama önce 17:00 müsait mi?
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: True  | Evet mi diyeyim bilemedim
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Bekle bir düşüneyim
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Şimdilik gerek yok
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Evet, ama sonra
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Peki, yapmayın
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: False | Neyse boşver
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: True  | Emin değilim
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: True  | Ne kadar tutar?
  ✅ iptal       | işlem yok   | teyit hâlâ bekliyor: True  | Yarın için müsait saatler neler?
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Evet
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | evet
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Evet, onaylıyorum.
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Tamam
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Onaylıyorum
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Evet lütfen
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Tamam, evet
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Olur
  ✅ iptal       | işlem yapıldı | teyit hâlâ bekliyor: False | Evet iptal et
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Tamam vazgeçtim
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Tamam, iptal etme
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Evet ama iptal etme, erteleyelim
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Olur mu, istemiyorum
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: True  | Tamam da önce ücretini söyle
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Hayır
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Yok, kalsın
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Hayır, vazgeçtim.
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Evet... aslında dur
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: True  | Tamam ama başka saate alalım
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: True  | Olur, ama önce 17:00 müsait mi?
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: True  | Evet mi diyeyim bilemedim
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Bekle bir düşüneyim
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Şimdilik gerek yok
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Evet, ama sonra
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Peki, yapmayın
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: False | Neyse boşver
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: True  | Emin değilim
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: True  | Ne kadar tutar?
  ✅ rezervasyon | işlem yok   | teyit hâlâ bekliyor: True  | Yarın için müsait saatler neler?
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Evet
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | evet
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Evet, onaylıyorum.
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Tamam
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Onaylıyorum
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Evet lütfen
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Tamam, evet
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Olur
  ✅ rezervasyon | işlem yapıldı | teyit hâlâ bekliyor: False | Evet iptal et

SONUÇ: tüm teyit testleri geçti.
```
