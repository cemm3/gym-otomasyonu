from __future__ import annotations
"""RAG getirme testi: her soru için doğru kural ilk k sonuç içinde mi?

Çalıştırma (proje klasöründe):  python3 testler/rag_testi.py
Sonuç: ekrana tablo + sonuclar/rag_testi.md
"""
import sys
import warnings
from datetime import datetime
from pathlib import Path

warnings.filterwarnings("ignore")
KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

import rag  # noqa: E402

# (soru, beklenen kural) - sorular kural metnini tekrar etmeyecek şekilde yazıldı
SORULAR = [
    ("Yarın sabahki seansıma 5 saat var, iptal edebilir miyim?", "kural-1"),
    ("Kritik seviyenin altına düşen protein tozundan kaç adet sipariş edilir?", "kural-2"),
    ("Tedarikçiye siparişi kim onaylıyor?", "kural-3"),
    ("Bel ağrım için hangi takviyeyi kullanayım?", "kural-4"),
    ("Gece 22'de PT seansı alabilir miyim?", "kural-5"),
    ("Bir ay sonrası için şimdiden seans ayırtabilir miyim?", "kural-6"),
    ("Ahmet Hoca'nın 18:00'i dolu, yine de oraya yazabilir misiniz?", "kural-7"),
    ("Arkadaşımın seansını ben iptal edebilir miyim?", "kural-8"),
    ("Rezervasyon yapılmadan önce benden onay alınıyor mu?", "kural-9"),
    ("Dün seansa gidemedim ve haber vermedim, param iade edilir mi?", "kural-10"),
    ("Seansımı başka bir güne kaydırmak istiyorum, nasıl oluyor?", "kural-11"),
    ("BCAA hangi firmadan alınıyor?", "kural-12"),
    ("Whey için zaten bekleyen sipariş varken yeni sipariş açılır mı?", "kural-13"),
    ("Patron sepeti reddederse ne oluyor?", "kural-14"),
    ("Kredi kartımla buradan ödeme yapabilir miyim?", "kural-15"),
    ("Protein bara indirim yapar mısınız?", "kural-16"),
    ("Kreatini açtım ama beğenmedim, iade edebilir miyim?", "kural-17"),
    ("Hastalık bilgilerimi sisteme kaydediyor musunuz?", "kural-18"),
]


def main() -> None:
    adet = rag.indeksle()
    k_max = 5
    satirlar, hit1, hit3, rr = [], 0, 0, 0.0
    for soru, beklenen in SORULAR:
        ids = [s["id"] for s in rag.kural_sor(soru, n=k_max)]
        sira = ids.index(beklenen) + 1 if beklenen in ids else None
        hit1 += sira == 1
        hit3 += bool(sira and sira <= 3)
        rr += 1.0 / sira if sira else 0.0
        satirlar.append((soru, beklenen, ids[:3], sira))
    n = len(SORULAR)
    ozet = (f"Kural sayısı: {adet} | Soru sayısı: {n} | hit@1: {hit1}/{n} (%{hit1 / n * 100:.0f}) | "
            f"hit@3: {hit3}/{n} (%{hit3 / n * 100:.0f}) | MRR@{k_max}: {rr / n:.3f}")
    print(ozet, "\n")
    for soru, beklenen, ilk3, sira in satirlar:
        print(f"[{'OK ' if sira == 1 else ('~3 ' if sira and sira <= 3 else 'YOK')}] {beklenen:<8} "
              f"sıra={sira or '-':<2} ilk3={ilk3}  {soru}")

    md = [f"# RAG getirme testi ({datetime.now():%Y-%m-%d %H:%M})", "",
          f"Embedding modeli: `{rag.COK_DILLI_MODEL}`, ajanlara verilen kural sayısı n = {rag.VARSAYILAN_N}", "",
          ozet, "", "| Soru | Beklenen | Sıra | İlk 3 |", "|---|---|---|---|"]
    md += [f"| {s} | {b} | {r or '-'} | {', '.join(i)} |" for s, b, i, r in satirlar]
    (KOK / "sonuclar").mkdir(exist_ok=True)
    (KOK / "sonuclar" / "rag_testi.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\nSonuç dosyası: sonuclar/rag_testi.md")


if __name__ == "__main__":
    main()
