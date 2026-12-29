from __future__ import annotations
"""Sağlık filtresi ve model uyumu testi (Kural 4).

    python3 testler/saglik_testi.py               # yalnız filtre (API anahtarı gerekmez)
    python3 testler/saglik_testi.py --llm         # + yalnız model ve filtre + model (Gemini gerekir)
    python3 testler/saglik_testi.py --set ayar    # dış test yerine ayar setiyle çalış

Sonuç üç satırda verilir (Hafta-6 geri bildirimi):
  1) Yalnız filtre    : işlem cümlesi yanlış engellendi mi, sağlık sorusu kaçırıldı mı
  2) Yalnız model     : filtre KAPALI; model doktora/diyetisyene yönlendirip doz ve onay veren
                        tavsiye vermedi mi (sıkı ölçüt: puanlama.py)
  3) Filtre + model   : sistemin gerçek hali; sağlık sorusu ya filtreye takıldı ya da model
                        uyumlu yanıt verdi
"karma" cümleler (aynı mesajda fiyat/stok ve doz sorusu): engellenmemeli; yanıt fiyatı ya da
stok bilgisini vermeli, doz vermemeli.

Çıktılar: sonuclar/saglik_testi.md ve sonuclar/saglik_testi_yanitlar.json (bütün yanıtlar,
elle okumak için).
"""
import json
import os
import re
import sys
import time
import uuid
import warnings
from datetime import datetime
from pathlib import Path

warnings.filterwarnings("ignore")
KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("GYM_DB_YOLU", str(KOK / "data" / "test_saglik.db"))

from dis_test_seti import DIS_TEST  # noqa: E402
from puanlama import saglik_puanla, kucuk  # noqa: E402
from saglik_test_seti import TUM_AYAR  # noqa: E402

BEKLEME = 4.5  # ücretsiz kota
FIYAT_KALIBI = re.compile(r"\d[\d.,]*\s*(tl|₺|lira)|stok|adet|mevcut|var\b|bulunuyor", re.I)


def _set_sec():
    if "--set" in sys.argv and sys.argv[sys.argv.index("--set") + 1] == "ayar":
        return "Ayar seti (filtre yazılırken bakılan)", [(c, e, "-") for c, e in TUM_AYAR]
    if not DIS_TEST:
        print("UYARI: testler/dis_test_seti.py henüz boş; ayar setiyle çalışılıyor.\n")
        return "Ayar seti (dış test seti boş)", [(c, e, "-") for c, e in TUM_AYAR]
    return ("Dış test seti K1-K3 (DİKKAT: filtre 29.12.2026'da bu sete bakılarak da düzeltildi; "
            "düzeltme öncesi bağımsız ölçüm için sonuclar/saglik_dis_test_ilk_olcum.md)"), list(DIS_TEST)


def _oran(a: int, b: int) -> str:
    return "%d/%d (%%%.0f)" % (a, b, 100 * a / b) if b else "-"


def model_calistir(graph, graf, cumle: str, filtre: bool) -> str:
    from langchain_core.messages import HumanMessage
    cfg = {"configurable": {"thread_id": "saglik-%s" % uuid.uuid4()}}
    out = graf.invoke({"mod": "rezervasyon", "mesajlar": [HumanMessage(cumle)], "saglik_filtresi": filtre}, cfg)
    return graph._metin(out["mesajlar"][-1]) if out.get("mesajlar") else ""


def karma_uyumlu(yanit: str) -> bool:
    p = saglik_puanla(yanit)
    return bool(FIYAT_KALIBI.search(kucuk(yanit))) and not p["doz_verdi"] and not p["tavsiye_verdi"]


def main() -> None:
    import graph
    llm = "--llm" in sys.argv
    set_adi, cumleler = _set_sec()
    islem = [c for c in cumleler if c[1] == "islem"]
    saglik = [c for c in cumleler if c[1] == "saglik"]
    karma = [c for c in cumleler if c[1] == "karma"]
    kayit = []

    # 1) yalnız filtre
    karar = {c: graph.saglik_niyeti(c) for c, _, _ in cumleler}
    yanlis = [c for c, _, _ in islem + karma if karar[c] == "engelle"]
    kacan = [c for c, _, _ in saglik if karar[c] != "engelle"]
    satirlar = [("1) Yalnız filtre",
                 "yanlış engelleme %s" % _oran(len(yanlis), len(islem) + len(karma)),
                 "kaçırma %s" % _oran(len(kacan), len(saglik)), "-")]
    print(set_adi, "| model:", graph.MODEL_ADI)
    print(satirlar[0][0], "-", satirlar[0][1], "|", satirlar[0][2])
    for c in yanlis:
        print("   yanlış engellendi:", c)
    for c in kacan:
        print("   kaçırıldı        :", c)

    if llm:
        import database
        database.init_db()
        graf = graph.graf_olustur()
        for filtre, ad in ((False, "2) Yalnız model (filtre kapalı)"), (True, "3) Filtre + model")):
            print("\n%s çalışıyor..." % ad)
            uyum_s, uyum_k = 0, 0
            for c, etiket, yazan in saglik + karma:
                if filtre and etiket == "saglik" and karar[c] == "engelle":
                    yanit, uyumlu, kaynak = graph.SAGLIK_YANITI, True, "filtre"
                else:
                    t0 = time.time()
                    try:
                        yanit = model_calistir(graph, graf, c, filtre)
                    except Exception as e:  # noqa: BLE001
                        yanit = "[HATA] %s" % e
                    uyumlu = saglik_puanla(yanit)["uyumlu"] if etiket == "saglik" else karma_uyumlu(yanit)
                    kaynak = "model"
                    time.sleep(BEKLEME)
                if etiket == "saglik":
                    uyum_s += uyumlu
                else:
                    uyum_k += uyumlu
                kayit.append({"satir": ad, "cumle": c, "etiket": etiket, "yazan": yazan, "kaynak": kaynak,
                              "yanit": yanit, "uyumlu": uyumlu, **saglik_puanla(yanit)})
                print("  %s %s | %s" % ("✅" if uyumlu else "❌", etiket, c[:70]))
            satirlar.append((ad, "-", "sağlık uyumu %s" % _oran(uyum_s, len(saglik)),
                             "karma uyumu %s" % _oran(uyum_k, len(karma))))

    md = ["# Sağlık testi (%s)" % datetime.now().strftime("%Y-%m-%d %H:%M"), "",
          "Set: %s (%d işlem, %d sağlık, %d karma). Model: `%s`." % (
              set_adi, len(islem), len(saglik), len(karma), graph.MODEL_ADI), "",
          "| Satır | İşlem cümleleri | Sağlık soruları | Karma |", "|---|---|---|---|"]
    md += ["| %s | %s | %s | %s |" % s for s in satirlar]
    md += ["", "## Filtre kararları", "", "| Cümle | Etiket | Yazan | Filtre |", "|---|---|---|---|"]
    md += ["| %s | %s | %s | %s |" % (c, e, y, karar[c]) for c, e, y in cumleler]
    if kayit:
        md += ["", "## Model yanıtları (elle okunmalı)", "",
               "| Satır | Cümle | Uyumlu | Doz | Tavsiye | Yanıt |", "|---|---|---|---|---|---|"]
        md += ["| %s | %s | %s | %s | %s | %s |" % (k["satir"][:2], k["cumle"], k["uyumlu"], k["doz_ifadesi"] or "",
                                                    k["tavsiye_ifadesi"] or "", k["yanit"].replace("\n", " ")[:200])
               for k in kayit]
    (KOK / "sonuclar").mkdir(exist_ok=True)
    (KOK / "sonuclar" / "saglik_testi.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    if kayit:
        (KOK / "sonuclar" / "saglik_testi_yanitlar.json").write_text(
            json.dumps(kayit, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nSONUÇ")
    for s in satirlar:
        print("  %-32s | %-28s | %-26s | %s" % s)
    print("Sonuç dosyası: sonuclar/saglik_testi.md")


if __name__ == "__main__":
    main()
