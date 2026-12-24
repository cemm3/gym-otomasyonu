from __future__ import annotations
"""MCP sunucusunu alt süreç olarak başlatıp bir MCP istemcisi gibi konuşur.

    python3 testler/mcp_testi.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


def main() -> None:
    ortam = dict(os.environ, GYM_DB_YOLU=str(KOK / "data" / "test_mcp.db"), PYTHONIOENCODING="utf-8")
    p = subprocess.Popen([sys.executable, str(KOK / "mcp_sunucu.py")], cwd=str(KOK), env=ortam,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, encoding="utf-8")
    sayac = [0]

    def gonder(yontem, params=None, bildirim=False):
        mesaj = {"jsonrpc": "2.0", "method": yontem}
        if params is not None:
            mesaj["params"] = params
        if not bildirim:
            sayac[0] += 1
            mesaj["id"] = sayac[0]
        p.stdin.write(json.dumps(mesaj, ensure_ascii=False) + "\n")
        p.stdin.flush()
        if bildirim:
            return None
        return json.loads(p.stdout.readline())

    basarili = True
    try:
        r = gonder("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                  "clientInfo": {"name": "mcp_testi", "version": "1"}})
        print("initialize ->", r["result"]["serverInfo"], "protokol", r["result"]["protocolVersion"])
        gonder("notifications/initialized", bildirim=True)

        r = gonder("tools/list")
        adlar = [t["name"] for t in r["result"]["tools"]]
        print("tools/list ->", adlar)
        yasakli = {"onayi_isle", "pt_iptal_et", "pt_rezervasyon_yap", "tedarik_sepeti_onaya_ekle"}
        if yasakli & set(adlar):
            print("HATA: onay gerektiren araç MCP'de sunuluyor:", yasakli & set(adlar))
            basarili = False

        r = gonder("tools/call", {"name": "kritik_stoklari_tara", "arguments": {}})
        kritik = json.loads(r["result"]["content"][0]["text"])
        print("tools/call kritik_stoklari_tara ->", [u["urun_adi"] for u in kritik])

        r = gonder("tools/call", {"name": "stok_durumu", "arguments": {"urun_adi": "whey"}})
        print("tools/call stok_durumu(whey) ->", r["result"]["content"][0]["text"])

        r = gonder("tools/call", {"name": "onayi_isle", "arguments": {"onay_id": 1, "onayla": True}})
        print("tools/call onayi_isle (sunulmamalı) ->", r.get("error"))
        basarili &= "error" in r

        r = gonder("bilinmeyen/yontem")
        basarili &= r.get("error", {}).get("code") == -32601
    finally:
        p.stdin.close()
        p.wait(timeout=10)
        hata_cikti = p.stderr.read()
        if hata_cikti.strip():
            print("sunucu stderr:", hata_cikti[-500:])
    print("\nSONUÇ:", "MCP sunucusu doğru çalışıyor." if basarili else "Sorun var (yukarıya bakın).")


if __name__ == "__main__":
    main()
