from __future__ import annotations
"""Basit MCP (Model Context Protocol) sunucusu - Python 3.9, ek paket gerektirmez.

Resmi `mcp` Python paketi Python 3.10+ istediği için protokolün temel alt kümesi
burada elle uygulanmıştır: JSON-RPC 2.0, stdio taşıması (her satır bir mesaj),
`initialize`, `notifications/initialized`, `ping`, `tools/list`, `tools/call`.

Sunulan araçlar YALNIZCA OKUMA yapar (takvim ve stok). Kayıt değiştiren ya da onay
gerektiren araçlar (pt_iptal_et, pt_rezervasyon_yap, tedarik_sepeti_onaya_ekle,
onayi_isle) bilerek sunulmaz: dış bir istemci insan onay kapısını atlayamasın
(Hou vd., 2025'teki MCP güvenlik riskleri).

Çalıştırma:   python3 mcp_sunucu.py          (stdin/stdout üzerinden konuşur)
Deneme:       python3 testler/mcp_testi.py
Claude Desktop vb. bir MCP istemcisine bağlamak için README'ye bakın.
"""

import json
import sys
import traceback

import database
import is_akislari
import tools

SUNUCU_BILGISI = {"name": "gym-otomasyonu", "version": "1.0.0"}
DESTEKLENEN_SURUMLER = ["2025-06-18", "2025-03-26", "2024-11-05"]

ARACLAR = {
    "musait_pt_saatleri": {
        "fonksiyon": tools.musait_pt_saatleri,
        "description": "Bugünden itibaren müsait PT saatlerini antrenör ve güne göre gruplayarak döndürür.",
        "inputSchema": {"type": "object", "properties": {
            "gun_sayisi": {"type": "integer", "description": "Kaç gün ileriye bakılacak (1-7)", "default": 2},
            "antrenor": {"type": "string", "description": "İsteğe bağlı antrenör adı"}}},
    },
    "uye_seanslarini_getir": {
        "fonksiyon": tools.uye_seanslarini_getir,
        "description": "Bir üyenin ileri tarihli, planlı PT seanslarını döndürür.",
        "inputSchema": {"type": "object", "properties": {
            "uye_adi": {"type": "string", "description": "Üyenin adı soyadı"}}, "required": ["uye_adi"]},
    },
    "stok_durumu": {
        "fonksiyon": tools.stok_durumu,
        "description": "Supplement bar ürünlerinin adı, birim fiyatı ve stok adedi.",
        "inputSchema": {"type": "object", "properties": {
            "urun_adi": {"type": "string", "description": "İsteğe bağlı ürün adı (kısmi eşleşme)"}}},
    },
    "kritik_stoklari_tara": {
        "fonksiyon": tools.kritik_stoklari_tara,
        "description": "Kritik eşiğin altındaki ürünleri ve kurala göre önerilen sipariş miktarını döndürür.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    "gunluk_rapor": {
        "fonksiyon": is_akislari.gunluk_rapor,
        "description": "Günlük işletme raporu: seanslar, bekleyen onaylar, kritik stok, yoğun saatler.",
        "inputSchema": {"type": "object", "properties": {
            "tarih": {"type": "string", "description": "İsteğe bağlı ISO tarih (YYYY-MM-DD)"}}},
    },
}


def _cevap(istek_id, sonuc=None, hata=None) -> dict:
    mesaj = {"jsonrpc": "2.0", "id": istek_id}
    if hata is not None:
        mesaj["error"] = hata
    else:
        mesaj["result"] = sonuc
    return mesaj


def isle(mesaj: dict):
    """Tek bir JSON-RPC mesajını işler; bildirimlerde (id yok) None döner."""
    yontem = mesaj.get("method")
    istek_id = mesaj.get("id")
    params = mesaj.get("params") or {}
    if istek_id is None:  # bildirim: cevap verilmez
        return None

    if yontem == "initialize":
        istenen = params.get("protocolVersion")
        surum = istenen if istenen in DESTEKLENEN_SURUMLER else DESTEKLENEN_SURUMLER[0]
        return _cevap(istek_id, {"protocolVersion": surum,
                                 "capabilities": {"tools": {"listChanged": False}},
                                 "serverInfo": SUNUCU_BILGISI,
                                 "instructions": "Spor salonu takvim ve stok araçları (salt okunur)."})
    if yontem == "ping":
        return _cevap(istek_id, {})
    if yontem == "tools/list":
        return _cevap(istek_id, {"tools": [
            {"name": ad, "description": a["description"], "inputSchema": a["inputSchema"]}
            for ad, a in ARACLAR.items()]})
    if yontem == "tools/call":
        ad = params.get("name")
        if ad not in ARACLAR:
            return _cevap(istek_id, hata={"code": -32602, "message": "Bilinmeyen araç: %s" % ad})
        izinli = set(ARACLAR[ad]["inputSchema"].get("properties", {}))
        argumanlar = {k: v for k, v in (params.get("arguments") or {}).items() if k in izinli}
        try:
            sonuc = ARACLAR[ad]["fonksiyon"](**argumanlar)
            metin = json.dumps(sonuc, ensure_ascii=False, default=str)
            return _cevap(istek_id, {"content": [{"type": "text", "text": metin}], "isError": False})
        except Exception as e:  # araç hatası protokol hatası değil, sonuç olarak döner
            return _cevap(istek_id, {"content": [{"type": "text", "text": "Hata: %s" % e}], "isError": True})
    return _cevap(istek_id, hata={"code": -32601, "message": "Yöntem bulunamadı: %s" % yontem})


def main() -> None:
    database.init_db()
    for satir in sys.stdin:
        satir = satir.strip()
        if not satir:
            continue
        try:
            mesaj = json.loads(satir)
        except ValueError:
            cevap = _cevap(None, hata={"code": -32700, "message": "Geçersiz JSON"})
        else:
            try:
                cevap = isle(mesaj)
            except Exception:
                traceback.print_exc(file=sys.stderr)  # günlük stderr'e; stdout yalnız protokol
                cevap = _cevap(mesaj.get("id"), hata={"code": -32603, "message": "Sunucu hatası"})
        if cevap is not None:
            sys.stdout.write(json.dumps(cevap, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
