from __future__ import annotations
"""Tek saat kaynağı: tüm modüller zamanı buradan alır.

İşletme İstanbul'da olduğu için zaman her zaman Europe/Istanbul saatine göre
hesaplanır; sunucu başka bir saat diliminde çalışsa bile 12 saat kuralı kaymaz.
Veritabanında saatler saat dilimi bilgisi olmadan (naive) ISO metin olarak durur.
"""

from datetime import datetime

ISLETME_SAAT_DILIMI = "Europe/Istanbul"


def simdi() -> datetime:
    """İşletmenin yerel saatini saat dilimi bilgisi olmadan döndürür."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo(ISLETME_SAAT_DILIMI)).replace(tzinfo=None)
    except Exception:  # zoneinfo/tzdata yoksa sistem saati
        return datetime.now()
