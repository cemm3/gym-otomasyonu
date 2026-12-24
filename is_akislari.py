from __future__ import annotations
"""Deterministik iş akışları (Workflow katmanı): günlük rapor ve yoğun saat analizi.

Bu modül LLM kullanmaz; aynı veritabanı durumu için her zaman aynı sonucu üretir.
Öneri raporundaki "Agent ve Workflow ayrımı": esnek kararlar ajanlarda,
denetlenebilir hesaplar burada.
"""

import json
from collections import Counter
from datetime import datetime, timedelta

from database import baglanti, bekleyen_onaylar, kritik_stoklari_getir
from saat import simdi as _simdi

GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def yogun_saat_analizi(gun_sayisi: int = 28) -> dict:
    """Son `gun_sayisi` gündeki gerçekleşen (tamamlanan) seansları saate ve güne göre sayar."""
    gun_sayisi = max(1, min(int(gun_sayisi), 365))
    simdi = _simdi()
    bas = (simdi - timedelta(days=gun_sayisi)).isoformat()
    with baglanti() as conn:
        satirlar = conn.execute(
            "SELECT baslangic, antrenor, durum FROM pt_takvimi WHERE baslangic >= ? AND baslangic < ?",
            (bas, simdi.isoformat()),
        ).fetchall()
    tamam = [r for r in satirlar if r["durum"] == "tamamlandi"]
    iptal = [r for r in satirlar if r["durum"] == "iptal"]
    saat_sayim = Counter(datetime.fromisoformat(r["baslangic"]).hour for r in tamam)
    gun_sayim = Counter(datetime.fromisoformat(r["baslangic"]).weekday() for r in tamam)
    antrenor_sayim = Counter(r["antrenor"] for r in tamam)
    toplam_talep = len(tamam) + len(iptal)
    return {
        "donem_gun": gun_sayisi,
        "tamamlanan_seans": len(tamam),
        "iptal_edilen_seans": len(iptal),
        "iptal_orani": round(len(iptal) / toplam_talep, 3) if toplam_talep else 0.0,
        "saate_gore": {f"{s:02d}:00": saat_sayim.get(s, 0) for s in range(9, 21)},
        "gune_gore": {GUNLER[g]: gun_sayim.get(g, 0) for g in range(7)},
        "en_yogun_saatler": [f"{s:02d}:00" for s, _ in saat_sayim.most_common(3)],
        "antrenore_gore": dict(antrenor_sayim),
    }


def gunluk_rapor(tarih: str | None = None) -> dict:
    """Verilen gün (varsayılan bugün) için işletme sahibine günlük özet."""
    simdi = _simdi()
    gun = datetime.fromisoformat(tarih) if tarih else simdi
    gun_bas = gun.replace(hour=0, minute=0, second=0, microsecond=0)
    gun_son = gun_bas + timedelta(days=1)
    yarin_son = gun_son + timedelta(days=1)
    with baglanti() as conn:
        bugun = [dict(r) for r in conn.execute(
            "SELECT id, antrenor, uye_adi, baslangic, durum FROM pt_takvimi "
            "WHERE baslangic >= ? AND baslangic < ? ORDER BY baslangic",
            (gun_bas.isoformat(), gun_son.isoformat()))]
        yarin = [dict(r) for r in conn.execute(
            "SELECT id, antrenor, uye_adi, baslangic FROM pt_takvimi "
            "WHERE durum = 'planlandi' AND baslangic >= ? AND baslangic < ? ORDER BY baslangic",
            (gun_son.isoformat(), yarin_son.isoformat()))]
    onaylar = [dict(r) for r in bekleyen_onaylar()]
    for o in onaylar:
        o["detay"] = json.loads(o["detay"])
    kritik = [{"urun_adi": r["urun_adi"], "stok_adedi": r["stok_adedi"], "kritik_esik": r["kritik_esik"]}
              for r in kritik_stoklari_getir()]
    analiz = yogun_saat_analizi(28)
    return {
        "tarih": gun_bas.date().isoformat(),
        "olusturma_zamani": simdi.isoformat(timespec="minutes"),
        "bugunku_seanslar": bugun,
        "yarinki_seanslar": yarin,
        "bekleyen_onaylar": {
            "pt_iptal": sum(1 for o in onaylar if o["tur"] == "pt_iptal"),
            "tedarik_siparisi": sum(1 for o in onaylar if o["tur"] == "tedarik_siparisi"),
            "bekleyen_tedarik_tutari_tl": sum(o["detay"].get("toplam_tutar", 0) for o in onaylar
                                              if o["tur"] == "tedarik_siparisi"),
        },
        "kritik_stoklar": kritik,
        "yogun_saat_analizi": analiz,
    }


def rapor_metni(r: dict) -> str:
    """gunluk_rapor() çıktısını okunabilir Markdown metne çevirir."""
    a = r["yogun_saat_analizi"]
    b = r["bekleyen_onaylar"]
    satirlar = [
        f"**Günlük Rapor – {r['tarih']}**",
        "",
        f"- Bugünkü seanslar: {len(r['bugunku_seanslar'])} "
        f"(planlı {sum(1 for s in r['bugunku_seanslar'] if s['durum'] == 'planlandi')}, "
        f"iptal {sum(1 for s in r['bugunku_seanslar'] if s['durum'] == 'iptal')})",
        f"- Yarınki planlı seanslar: {len(r['yarinki_seanslar'])}",
        f"- Bekleyen onaylar: {b['pt_iptal']} PT iptali, {b['tedarik_siparisi']} tedarik siparişi "
        f"(toplam {b['bekleyen_tedarik_tutari_tl']:.0f} TL)",
        "- Kritik stok: " + (", ".join(f"{k['urun_adi']} ({k['stok_adedi']}/{k['kritik_esik']})"
                                     for k in r["kritik_stoklar"]) or "yok"),
        "",
        f"**Son {a['donem_gun']} gün:** {a['tamamlanan_seans']} seans tamamlandı, "
        f"{a['iptal_edilen_seans']} iptal (iptal oranı %{a['iptal_orani'] * 100:.0f}).",
        "- En yoğun saatler: " + (", ".join(a["en_yogun_saatler"]) or "veri yok"),
        "- Antrenöre göre: " + (", ".join(f"{k}: {v}" for k, v in a["antrenore_gore"].items()) or "veri yok"),
    ]
    return "\n".join(satirlar)


if __name__ == "__main__":
    from database import init_db
    init_db()
    print(rapor_metni(gunluk_rapor()))
