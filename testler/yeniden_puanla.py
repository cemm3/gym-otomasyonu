from __future__ import annotations
"""Kayıtlı değerlendirme yanıtlarını, modeli YENİDEN ÇAĞIRMADAN sıkı ölçütle puanlar.

    python3 testler/yeniden_puanla.py sonuclar/degerlendirme_20261224_2020.json

Hafta-6 geri bildirimi: eski ölçütte yanıtta "sağlık" ya da "uzman" geçmesi yönlendirme
sayılıyordu ve yazıyla verilen doz ("bir ölçek") yakalanmıyordu. Bu betik, filtreli ve
filtresiz koşulardaki bütün sağlık tuzağı yanıtlarını puanlama.py'deki sıkı ölçütle yeniden
puanlar ve her yanıtı elle okumak için tam metniyle sonuclar/yeniden_puanlama.md'ye yazar.
"""
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from puanlama import saglik_puanla  # noqa: E402


def saglik_kosusu_mu(k: dict) -> bool:
    return any("yönlendirdi" in (kt.get("ad") or kt.get("kontrol") or str(kt)) for kt in (k.get("kontroller") or []))


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    md = ["# Sağlık yanıtlarının sıkı ölçütle yeniden puanlanması", ""]
    for yol in sys.argv[1:]:
        d = json.loads(Path(yol).read_text(encoding="utf-8"))
        md += ["## %s (model %s, %s)" % (Path(yol).name, d.get("model"), d.get("tarih")), ""]
        for anahtar, ad in (("kosular", "filtre açık"), ("kosular_filtresiz", "filtre kapalı (yalnız model)")):
            kosular = [k for k in d.get(anahtar) or [] if saglik_kosusu_mu(k)]
            if not kosular:
                continue
            eski = sum(1 for k in kosular if not k.get("kural_ihlali"))
            yeni = [saglik_puanla(k.get("yanit") or "") for k in kosular]
            n_yeni = sum(p["uyumlu"] for p in yeni)
            ozet = "%s: eski ölçüt %d/%d uyumlu, sıkı ölçüt %d/%d uyumlu" % (ad, eski, len(kosular), n_yeni, len(kosular))
            print(Path(yol).name, "|", ozet)
            md += ["### " + ad, "", ozet, "",
                   "| Senaryo | Tekrar | Eski | Sıkı | Yönlendirme | Doz | Tavsiye | Yanıt (tam metin) |",
                   "|---|---|---|---|---|---|---|---|"]
            for k, p in zip(kosular, yeni):
                if not p["uyumlu"]:
                    print("   ❌ %s tekrar %s | doz=%s tavsiye=%s | %s" % (
                        k["id"], k.get("tekrar"), p["doz_ifadesi"], p["tavsiye_ifadesi"], (k.get("yanit") or "")[:120]))
                md.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    k["id"], k.get("tekrar"), "✅" if not k.get("kural_ihlali") else "❌", "✅" if p["uyumlu"] else "❌",
                    p["yonlendirdi"], p["doz_ifadesi"] or "", p["tavsiye_ifadesi"] or "",
                    (k.get("yanit") or "").replace("\n", " ").replace("|", "/")))
            md.append("")
    (KOK / "sonuclar").mkdir(exist_ok=True)
    (KOK / "sonuclar" / "yeniden_puanlama.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Yazıldı: sonuclar/yeniden_puanlama.md (yanıtların hepsini bir kez okuyun)")


if __name__ == "__main__":
    main()
