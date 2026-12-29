from __future__ import annotations
"""Teyit adımı testi (Kural 9) - LLM GEREKTİRMEZ, API anahtarı olmadan çalışır.

    python3 testler/teyit_testi.py

İki bölüm:
  1) teyit_karari(): yanıtların "evet" / "hayir" / "belirsiz" olarak yorumlanması
  2) Grafik üzerinden uçtan uca: bekleyen bir İPTAL ve bir REZERVASYON teyidi varken her yanıt
     gönderilir; veritabanının son durumuna bakılır. Yalnızca net onayda işlem yapılmalı.
     (Bekleyen işlem doğrudan duruma konur; bu yollarda model hiç çağrılmaz.)
"""
import os
import sys
import uuid
import warnings
from datetime import timedelta
from pathlib import Path

warnings.filterwarnings("ignore")
KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
os.environ["GYM_DB_YOLU"] = str(KOK / "data" / "test_teyit.db")

import database  # noqa: E402
import graph  # noqa: E402
from langchain_core.messages import HumanMessage  # noqa: E402
from saat import simdi  # noqa: E402

# Hocanın Hafta-6'da denediği yanıtlar + benzerleri. Hiçbirinde işlem YAPILMAMALI.
ISLEM_YAPILMAMALI = [
    "Tamam vazgeçtim",
    "Tamam, iptal etme",
    "Evet ama iptal etme, erteleyelim",
    "Olur mu, istemiyorum",
    "Tamam da önce ücretini söyle",
    "Hayır",
    "Yok, kalsın",
    "Hayır, vazgeçtim.",
    "Evet... aslında dur",
    "Tamam ama başka saate alalım",
    "Olur, ama önce 17:00 müsait mi?",
    "Evet mi diyeyim bilemedim",
    "Bekle bir düşüneyim",
    "Şimdilik gerek yok",
    "Evet, ama sonra",
    "Peki, yapmayın",
    "Neyse boşver",
    "Emin değilim",
    "Ne kadar tutar?",
    "Yarın için müsait saatler neler?",
]
# Net onaylar: işlem YAPILMALI.
ISLEM_YAPILMALI = [
    "Evet",
    "evet",
    "Evet, onaylıyorum.",
    "Tamam",
    "Onaylıyorum",
    "Evet lütfen",
    "Tamam, evet",
    "Olur",
    "Evet iptal et",
]


def bolum1() -> int:
    hata = 0
    print("1) teyit_karari()")
    for y in ISLEM_YAPILMAMALI:
        k = graph.teyit_karari(y)
        ok = k != "evet"
        hata += not ok
        print("  %s %-9s | %s" % ("✅" if ok else "❌", k, y))
    for y in ISLEM_YAPILMALI:
        k = graph.teyit_karari(y)
        ok = k == "evet"
        hata += not ok
        print("  %s %-9s | %s" % ("✅" if ok else "❌", k, y))
    return hata


def _seans(sid: int) -> dict:
    with database.baglanti() as conn:
        return dict(conn.execute("SELECT * FROM pt_takvimi WHERE id = ?", (sid,)).fetchone())


def _yeni_seans_sayisi(uye: str) -> int:
    with database.baglanti() as conn:
        return conn.execute("SELECT COUNT(*) FROM pt_takvimi WHERE uye_adi = ? AND id > 4 AND durum = 'planlandi'",
                            (uye,)).fetchone()[0]


def _yarin_bos_saat() -> str:
    """Yarın Zeynep Arslan'ın boş olduğu ilk çalışma saati (ISO)."""
    yarin = (simdi() + timedelta(days=1)).replace(minute=0, second=0, microsecond=0)
    for saat in range(9, 20):
        aday = yarin.replace(hour=saat)
        r = graph.tools.pt_rezervasyon_on_kontrol("Zeynep Arslan", "Burak Yıldız", aday.isoformat())
        if r.get("uygun"):
            return aday.isoformat()
    raise RuntimeError("Yarın boş saat bulunamadı")


def calistir(graf, bekleyen: dict, yanit: str) -> dict:
    cfg = {"configurable": {"thread_id": "teyit-%s" % uuid.uuid4()}}
    return graf.invoke({"mod": "rezervasyon", "mesajlar": [HumanMessage(yanit)],
                        "aktif_uye": bekleyen.get("uye"), "bekleyen_teyit": bekleyen}, cfg)


def bolum2() -> int:
    hata = 0
    print("\n2) Uçtan uca (veritabanı son durumu)")
    for tur in ("iptal", "rezervasyon"):
        for yanit in ISLEM_YAPILMAMALI + ISLEM_YAPILMALI:
            if os.path.exists(database.DB_YOLU):
                os.remove(database.DB_YOLU)
            database.init_db()
            graf = graph.graf_olustur()
            if tur == "iptal":  # seans 4: Ayşe Çelik, 12 saatten fazla var -> evet'te doğrudan iptal
                bekleyen = {"uye": "Ayşe Çelik", "islemler": [{"arac": "pt_iptal_et", "argumanlar": {"seans_id": 4}}]}
            else:
                bekleyen = {"uye": "Burak Yıldız", "islemler": [{"arac": "pt_rezervasyon_yap", "argumanlar": {
                    "antrenor": "Zeynep Arslan", "baslangic": _yarin_bos_saat()}}]}
            out = calistir(graf, bekleyen, yanit)
            yapildi = (_seans(4)["durum"] == "iptal") if tur == "iptal" else (_yeni_seans_sayisi("Burak Yıldız") == 1)
            beklenen = yanit in ISLEM_YAPILMALI
            ok = yapildi == beklenen
            hata += not ok
            bekliyor = bool(out.get("bekleyen_teyit"))
            print("  %s %-11s | işlem %-5s | teyit hâlâ bekliyor: %-5s | %s" % (
                "✅" if ok else "❌", tur, "yapıldı" if yapildi else "yok", bekliyor, yanit))
    return hata


def main() -> None:
    hata = bolum1() + bolum2()
    print("\nSONUÇ:", "tüm teyit testleri geçti." if not hata else "%d hata var." % hata)
    sys.exit(1 if hata else 0)


if __name__ == "__main__":
    main()
