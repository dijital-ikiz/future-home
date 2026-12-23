"""Aylık özetin CSV dosyası (Issue #30)."""
from __future__ import annotations

import csv
import io

from core.calculator import DEFAULT_UNIT_PRICE, device_breakdown
from core.carbon import co2_kg
from core.models import House

COLUMNS = ["Cihaz", "Oda", "Güç (W)", "Günlük kullanım (saat)", "Haftada gün", "Aylık tüketim (kWh)",
           "Aylık maliyet (TL)", "Aylık karbon (kg CO2 eşd.)", "Pay (%)"]


def _number(value: float, digits: int = 2) -> str:
    """Türkçe Excel'in sayı olarak tanıdığı yazım: ondalık virgül, binlik ayırıcı yok."""
    return f"{value:.{digits}f}".replace(".", ",")


def _text(value: str) -> str:
    """Hücre formül gibi başlıyorsa Excel çalıştırmasın diye başına kesme işareti koyar."""
    return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value


def monthly_csv(house: House, unit_price: float = DEFAULT_UNIT_PRICE) -> bytes:
    """Cihaz cihaz aylık özet ve toplam satırı; en çok tüketen başta.

    Noktalı virgül ve UTF-8 BOM kullanılır; dosya Türkçe Excel'de doğrudan sütunlara ayrılmış açılır.
    """
    rows = device_breakdown(house, unit_price)
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";", lineterminator="\r\n")
    writer.writerow(COLUMNS)
    for r in rows:
        d = house.get_device(r["name"])
        writer.writerow([_text(d.name), _text(d.room), _number(d.power_w, 0), _number(d.hours_per_day),
                         _number(d.days_per_week, 0), _number(r["kwh"]), _number(r["cost"]),
                         _number(co2_kg(r["kwh"])), _number(r["share_percent"], 1)])
    kwh = sum(r["kwh"] for r in rows)
    writer.writerow(["Toplam", "", "", "", "", _number(kwh), _number(sum(r["cost"] for r in rows)),
                     _number(co2_kg(kwh)), _number(sum(r["share_percent"] for r in rows), 1)])
    return out.getvalue().encode("utf-8-sig")
