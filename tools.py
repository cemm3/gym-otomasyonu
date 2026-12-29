from __future__ import annotations

"""Sahte (mock) işletme API'leri: PT takvimi, stok ve onay kuyruğu.

Bu fonksiyonlar LLM'e doğrudan verilmez; graph.py içindeki @tool sarmalayıcıları verilir.
`onayi_isle` ise ASLA ajana verilmez: onu yalnızca insan (patron) onay kapısı çağırır.
"""

import json
from datetime import datetime, time, timedelta

from saat import simdi as _simdi

from database import (
    baglanti,
    bekleyen_onaylar,
    kritik_stoklari_getir,
    onaya_gonder,
)

# --- İşletme sabitleri (kurallar isletme_kurallari.txt ile aynı olmalı) ---
IPTAL_SINIRI_SAAT = 12          # Kural 1
TEDARIK_CARPANI = 2             # Kural 2
ACILIS_SAATI, KAPANIS_SAATI = 9, 21
SEANS_SURESI = timedelta(hours=1)

_TR = str.maketrans("İIıÇçĞğÖöŞşÜü", "iiiccggoossuu")


def _norm(metin: str) -> str:
    """Türkçe karakterleri sadeleştirip küçük harfe çevirir (isim eşleştirme için)."""
    return metin.translate(_TR).lower().strip()


# ---------------------------------------------------------------- PT takvimi

def musait_pt_saatleri(gun_sayisi: int = 2, antrenor: str | None = None) -> list[dict]:
    """Bugünden itibaren müsait PT saatlerini antrenör ve güne göre gruplayarak döndürür."""
    gun_sayisi = max(1, min(int(gun_sayisi), 7))
    simdi = _simdi()

    with baglanti() as conn:
        antrenorler = [
            r["antrenor"]
            for r in conn.execute("SELECT DISTINCT antrenor FROM pt_takvimi ORDER BY antrenor")
        ]
        dolu = [
            (r["antrenor"], datetime.fromisoformat(r["baslangic"]), datetime.fromisoformat(r["bitis"]))
            for r in conn.execute(
                "SELECT antrenor, baslangic, bitis FROM pt_takvimi WHERE durum = 'planlandi'"
            )
        ]

    if antrenor:
        antrenorler = [a for a in antrenorler if _norm(antrenor) in _norm(a)]

    sonuc = []
    for a in antrenorler:
        for g in range(gun_sayisi):
            gun = (simdi + timedelta(days=g)).date()
            saatler = []
            for saat in range(ACILIS_SAATI, KAPANIS_SAATI):
                bas = datetime.combine(gun, time(saat))
                bit = bas + SEANS_SURESI
                if bas <= simdi:
                    continue
                if any(da == a and bas < dbit and bit > dbas for da, dbas, dbit in dolu):
                    continue
                saatler.append(f"{saat:02d}:00")
            if saatler:
                sonuc.append({"antrenor": a, "tarih": gun.isoformat(), "saatler": saatler})
    return sonuc


def uye_seanslarini_getir(uye_adi: str) -> list[dict]:
    """Üyenin ileri tarihli, planlı seanslarını döndürür (iptal için seans_id gerekir)."""
    simdi = _simdi()
    with baglanti() as conn:
        satirlar = conn.execute(
            "SELECT * FROM pt_takvimi WHERE durum = 'planlandi' ORDER BY baslangic"
        ).fetchall()
    sonuc = []
    for r in satirlar:
        bas = datetime.fromisoformat(r["baslangic"])
        if bas > simdi and _norm(uye_adi) in _norm(r["uye_adi"]):
            sonuc.append(
                {
                    "seans_id": r["id"],
                    "uye_adi": r["uye_adi"],
                    "antrenor": r["antrenor"],
                    "baslangic": r["baslangic"],
                    "kalan_saat": round((bas - simdi).total_seconds() / 3600, 1),
                }
            )
    return sonuc


def _antrenor_bul(antrenor: str) -> str | None:
    with baglanti() as conn:
        adlar = [r["antrenor"] for r in conn.execute("SELECT DISTINCT antrenor FROM pt_takvimi")]
    eslesen = [a for a in adlar if antrenor and _norm(antrenor) in _norm(a)]
    return eslesen[0] if len(eslesen) == 1 else None


def _kayitli_uye(uye_adi: str) -> str | None:
    """Ad uyeler tablosunda kayıtlıysa kayıttaki tam adı döndürür (Hafta-6: misafir kaydı açılmaz)."""
    with baglanti() as conn:
        adlar = [r["ad_soyad"] for r in conn.execute("SELECT ad_soyad FROM uyeler")]
    eslesen = [a for a in adlar if _norm(a) == _norm(uye_adi)]
    return eslesen[0] if len(eslesen) == 1 else None


def pt_rezervasyon_on_kontrol(antrenor: str, uye_adi: str, baslangic: str) -> dict:
    """Rezervasyonun yapılıp yapılamayacağını KAYIT AÇMADAN denetler (teyit öncesi).

    Döner: {"uygun": True, "antrenor": ..., "baslangic": ...} ya da {"uygun": False, "hata": <sebep>}
    """
    try:
        bas = datetime.fromisoformat(str(baslangic).replace("Z", "+00:00"))
    except ValueError:
        return {"uygun": False, "hata": "Geçersiz tarih formatı. Örnek: 2026-12-16T14:00:00"}
    bas = bas.replace(tzinfo=None, second=0, microsecond=0)  # işletme saati (Europe/Istanbul) kabul edilir
    tam_ad = _antrenor_bul(antrenor)
    if tam_ad is None:
        return {"uygun": False, "hata": f"Antrenör bulunamadı: '{antrenor}'. Antrenörler: Ahmet Yılmaz, Zeynep Arslan."}
    if not uye_adi or not str(uye_adi).strip():
        return {"uygun": False, "hata": "Üye adı belirtilmedi."}
    if _norm(uye_adi) in _norm(tam_ad) or _norm(tam_ad) in _norm(uye_adi):
        return {"uygun": False, "hata": "Üye adı ile antrenör adı karışmış görünüyor; üye kim?"}
    kayitli = _kayitli_uye(uye_adi)
    if kayitli is None:
        return {"uygun": False, "hata": f"Kayıtlı üye bulunamadı: '{uye_adi}'. Rezervasyon yalnızca kayıtlı üyeler adına açılır."}
    uye_adi = kayitli
    simdi = _simdi()
    if bas.minute != 0 or not (ACILIS_SAATI <= bas.hour < KAPANIS_SAATI):
        return {"uygun": False, "hata": f"Seanslar {ACILIS_SAATI:02d}:00-{KAPANIS_SAATI - 1:02d}:00 arasında saat başında başlar (Kural 5)."}
    if bas <= simdi:
        return {"uygun": False, "hata": "Geçmiş bir saate rezervasyon yapılamaz."}
    if bas.date() > (simdi + timedelta(days=7)).date():
        return {"uygun": False, "hata": "Rezervasyon en fazla 7 gün sonrası için yapılabilir (Kural 6)."}
    with baglanti() as conn:
        dolu = conn.execute(
            "SELECT 1 FROM pt_takvimi WHERE antrenor = ? AND durum = 'planlandi' AND baslangic < ? AND bitis > ?",
            (tam_ad, (bas + SEANS_SURESI).isoformat(), bas.isoformat()),
        ).fetchone()
        uye_dolu = conn.execute(
            "SELECT antrenor FROM pt_takvimi WHERE uye_adi = ? AND durum = 'planlandi' AND baslangic < ? AND bitis > ?",
            (uye_adi, (bas + SEANS_SURESI).isoformat(), bas.isoformat()),
        ).fetchone()
    if dolu:
        return {"uygun": False, "hata": f"{tam_ad} için {bas:%d.%m.%Y %H:%M} dolu (Kural 7). Aynı gün başka bir saat seçin."}
    if uye_dolu:
        return {"uygun": False, "hata": f"{uye_adi} adına {bas:%d.%m.%Y %H:%M} için zaten bir seans var "
                                        f"({uye_dolu['antrenor']} ile). Aynı saate ikinci seans açılmaz (Kural 7)."}
    return {"uygun": True, "antrenor": tam_ad, "uye_adi": uye_adi, "baslangic": bas.isoformat()}


def pt_rezervasyon_yap(antrenor: str, uye_adi: str, baslangic: str) -> dict:
    """Müsait bir saate PT seansı oluşturur. baslangic: ISO format, örn. 2026-12-16T14:00:00"""
    kontrol = pt_rezervasyon_on_kontrol(antrenor, uye_adi, baslangic)
    if not kontrol["uygun"]:
        return {"basarili": False, "hata": kontrol["hata"]}
    bas = datetime.fromisoformat(kontrol["baslangic"])
    with baglanti() as conn:
        cur = conn.execute(
            "INSERT INTO pt_takvimi (antrenor, uye_adi, baslangic, bitis) VALUES (?, ?, ?, ?)",
            (kontrol["antrenor"], kontrol["uye_adi"], bas.isoformat(), (bas + SEANS_SURESI).isoformat()),
        )
        seans_id = cur.lastrowid
    return {
        "basarili": True,
        "seans_id": seans_id,
        "antrenor": kontrol["antrenor"],
        "uye_adi": kontrol["uye_adi"],
        "baslangic": bas.isoformat(),
    }


def pt_iptal_on_kontrol(seans_id: int, uye_adi: str | None = None) -> dict:
    """İptalin denenebilir olup olmadığını KAYDA DOKUNMADAN denetler (teyit öncesi)."""
    with baglanti() as conn:
        s = conn.execute("SELECT * FROM pt_takvimi WHERE id = ?", (seans_id,)).fetchone()
    if s is None:
        return {"uygun": False, "hata": f"{seans_id} numaralı seans bulunamadı."}
    if uye_adi and _norm(uye_adi) != _norm(s["uye_adi"]):
        return {"uygun": False, "hata": "Bu seans size ait değil; yalnızca kendi seanslarınızda işlem yapabilirsiniz."}
    if s["durum"] != "planlandi":
        return {"uygun": False, "hata": f"Seans zaten '{s['durum']}' durumunda."}
    kalan = (datetime.fromisoformat(s["baslangic"]) - _simdi()).total_seconds() / 3600
    if kalan <= 0:
        return {"uygun": False, "hata": "Seans saati geçmiş, iptal edilemez."}
    return {"uygun": True, "seans_id": seans_id, "uye_adi": s["uye_adi"], "baslangic": s["baslangic"],
            "kalan_saat": round(kalan, 1), "patron_onayi_gerekir": kalan < IPTAL_SINIRI_SAAT}


def pt_iptal_et(seans_id: int, uye_adi: str | None = None) -> dict:
    """12 saat veya daha fazla varsa seansı iptal eder; daha az varsa onay kuyruğuna atar.

    uye_adi verilirse (üye ekranı) seansın o üyeye ait olması zorunludur; bu değer
    LLM'den değil, giriş yapmış üyeden gelir (graph.py araç bağlama).
    """
    with baglanti() as conn:
        s = conn.execute("SELECT * FROM pt_takvimi WHERE id = ?", (seans_id,)).fetchone()
        if s is None:
            return {"durum": "hata", "mesaj": f"{seans_id} numaralı seans bulunamadı."}
        if uye_adi and _norm(uye_adi) != _norm(s["uye_adi"]):
            return {"durum": "hata", "mesaj": "Bu seans size ait değil; yalnızca kendi seanslarınızda işlem yapabilirsiniz."}
        if s["durum"] != "planlandi":
            return {"durum": "hata", "mesaj": f"Seans zaten '{s['durum']}' durumunda."}

        bas = datetime.fromisoformat(s["baslangic"])
        kalan = (bas - _simdi()).total_seconds() / 3600
        if kalan <= 0:
            return {"durum": "hata", "mesaj": "Seans saati geçmiş, iptal edilemez."}

        if kalan >= IPTAL_SINIRI_SAAT:
            conn.execute("UPDATE pt_takvimi SET durum = 'iptal' WHERE id = ?", (seans_id,))
            return {
                "durum": "iptal_edildi",
                "seans_id": seans_id,
                "kalan_saat": round(kalan, 1),
                "mesaj": "Seans ücretsiz olarak iptal edildi.",
            }
        detay = {
            "seans_id": seans_id,
            "uye_adi": s["uye_adi"],
            "antrenor": s["antrenor"],
            "baslangic": s["baslangic"],
            "kalan_saat": round(kalan, 1),
        }

    # 12 saatten az kaldı -> patron onayı gerekir
    for o in bekleyen_onaylar():
        if o["tur"] == "pt_iptal" and json.loads(o["detay"]).get("seans_id") == seans_id:
            return {
                "durum": "onay_bekliyor",
                "onay_id": o["id"],
                "mesaj": "Bu seans için iptal talebi zaten patron onayında bekliyor.",
            }
    onay_id = onaya_gonder("pt_iptal", detay)
    return {
        "durum": "onaya_gonderildi",
        "onay_id": onay_id,
        "kalan_saat": detay["kalan_saat"],
        "mesaj": "Seansa 12 saatten az kaldığı için iptal talebi patron onayına gönderildi.",
    }


def uye_bul(uye_no: str) -> dict | None:
    """Üye numarasından üyeyi bulur (arayüz girişi için; ajana verilmez)."""
    with baglanti() as conn:
        r = conn.execute("SELECT * FROM uyeler WHERE uye_no = ?", ((uye_no or "").strip().upper(),)).fetchone()
    return dict(r) if r else None


# ---------------------------------------------------------------- Stok / tedarik

def stok_durumu(urun_adi: str | None = None) -> list[dict]:
    """Ürünlerin adı, birim fiyatı ve stokta olup olmadığını döndürür (salt okunur).

    urun_adi verilirse adında bu metni içeren ürünler döner. Sağlık bilgisi içermez (Kural 4).
    """
    with baglanti() as conn:
        satirlar = conn.execute("SELECT * FROM stoklar ORDER BY id").fetchall()
    sonuc = []
    for r in satirlar:
        if urun_adi and _norm(urun_adi) not in _norm(r["urun_adi"]):
            continue
        sonuc.append({"urun_adi": r["urun_adi"], "birim_fiyat_tl": r["birim_fiyat"],
                      "stokta_var": r["stok_adedi"] > 0, "stok_adedi": r["stok_adedi"]})
    return sonuc


def kritik_stoklari_tara() -> list[dict]:
    """Kritik eşiğin altındaki ürünleri, kurala göre önerilen sipariş miktarıyla döndürür."""
    return [
        {
            "urun_id": r["id"],
            "urun_adi": r["urun_adi"],
            "stok_adedi": r["stok_adedi"],
            "kritik_esik": r["kritik_esik"],
            "onerilen_miktar": r["kritik_esik"] * TEDARIK_CARPANI,
            "tedarikci": r["tedarikci"],
            "birim_fiyat": r["birim_fiyat"],
        }
        for r in kritik_stoklari_getir()
    ]


def tedarik_sepeti_onaya_ekle(urun_idleri: list[int] | None = None) -> dict:
    """Kritik ürünler için tedarikçi bazlı sepet hazırlar ve onay kuyruğuna ekler.

    Miktar her zaman kritik eşiğin TEDARIK_CARPANI katıdır; çağıran (LLM) miktar belirleyemez.
    Sipariş verilmez, yalnızca 'beklemede' kayıt oluşur.
    """
    kritik = {u["urun_id"]: u for u in kritik_stoklari_tara()}
    istenen = list(kritik) if not urun_idleri else list(dict.fromkeys(int(i) for i in urun_idleri))

    bekleyen = set()
    for o in bekleyen_onaylar():
        if o["tur"] == "tedarik_siparisi":
            bekleyen.update(k["urun_id"] for k in json.loads(o["detay"])["kalemler"])

    atlanan, gruplar = [], {}
    for uid in istenen:
        u = kritik.get(uid)
        if u is None:
            atlanan.append({"urun_id": uid, "neden": "Ürün kritik seviyenin altında değil veya bulunamadı."})
        elif uid in bekleyen:
            atlanan.append({"urun_id": uid, "neden": "Bu ürün için zaten onay bekleyen bir sipariş var."})
        else:
            miktar = u["onerilen_miktar"]
            gruplar.setdefault(u["tedarikci"], []).append(
                {
                    "urun_id": uid,
                    "urun_adi": u["urun_adi"],
                    "miktar": miktar,
                    "birim_fiyat": u["birim_fiyat"],
                    "tutar": miktar * u["birim_fiyat"],
                }
            )

    olusturulan = []
    for tedarikci, kalemler in gruplar.items():
        detay = {
            "tedarikci": tedarikci,
            "kalemler": kalemler,
            "toplam_tutar": sum(k["tutar"] for k in kalemler),
        }
        olusturulan.append({"onay_id": onaya_gonder("tedarik_siparisi", detay), **detay})

    return {
        "olusturulan_onaylar": olusturulan,
        "atlananlar": atlanan,
        "not": "Sipariş henüz verilmedi; patron onayı bekleniyor.",
    }


# ---------------------------------------------------------------- Onay kuyruğu

def onay_getir(onay_id: int) -> dict | None:
    with baglanti() as conn:
        r = conn.execute("SELECT * FROM onay_kuyrugu WHERE id = ?", (onay_id,)).fetchone()
    if r is None:
        return None
    kayit = dict(r)
    kayit["detay"] = json.loads(kayit["detay"])
    return kayit


def onayi_isle(onay_id: int, onayla: bool, karar_notu: str = "") -> dict:
    """Patron kararını uygular. YALNIZCA insan onay kapısı çağırmalıdır.

    - tedarik_siparisi onaylanırsa: sipariş kesinleşir (mock) ve stok güncellenir.
    - pt_iptal onaylanırsa: seans iptal edilir.
    - Reddedilirse: hiçbir değişiklik yapılmaz, gerekçe (karar_notu) kayda geçer.
    """
    with baglanti() as conn:
        r = conn.execute("SELECT * FROM onay_kuyrugu WHERE id = ?", (onay_id,)).fetchone()
        if r is None:
            return {"onay_id": onay_id, "basarili": False, "mesaj": f"Onay kaydı {onay_id} bulunamadı."}
        if r["durum"] != "beklemede":
            return {
                "onay_id": onay_id,
                "basarili": False,
                "mesaj": f"Onay {onay_id} zaten '{r['durum']}' durumunda.",
            }

        detay = json.loads(r["detay"])
        mesaj = ""
        if onayla and r["tur"] == "tedarik_siparisi":
            for k in detay["kalemler"]:
                conn.execute(
                    "UPDATE stoklar SET stok_adedi = stok_adedi + ? WHERE id = ?",
                    (k["miktar"], k["urun_id"]),
                )
            mesaj = (
                f"Sipariş SIP-{onay_id:04d} onaylandı ({detay['tedarikci']}, "
                f"{detay['toplam_tutar']:.0f} TL); stoklar güncellendi."
            )
        elif onayla and r["tur"] == "pt_iptal":
            conn.execute(
                "UPDATE pt_takvimi SET durum = 'iptal' WHERE id = ? AND durum = 'planlandi'",
                (detay["seans_id"],),
            )
            mesaj = f"{detay['uye_adi']} için {detay['baslangic']} seansının iptali onaylandı."
        elif not onayla:
            mesaj = f"Onay {onay_id} ({r['tur']}) reddedildi; işlem yapılmadı."
            if karar_notu:
                mesaj += f" Gerekçe: {karar_notu}"

        conn.execute(
            "UPDATE onay_kuyrugu SET durum = ?, karar_zamani = ?, karar_notu = ? WHERE id = ?",
            (
                "onaylandi" if onayla else "reddedildi",
                _simdi().isoformat(),
                karar_notu,
                onay_id,
            ),
        )
    return {"onay_id": onay_id, "basarili": True, "onaylandi": bool(onayla), "mesaj": mesaj}


if __name__ == "__main__":
    from database import init_db

    init_db()
    print("Müsait saatler:", musait_pt_saatleri(1))
    print("Kritik stoklar:", [u["urun_adi"] for u in kritik_stoklari_tara()])
