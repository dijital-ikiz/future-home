"""Karbon ayak izi ve aylık CSV özeti (Issue #30)."""

import csv
import io

import pytest

from core.calculator import house_monthly_cost, house_monthly_kwh
from core.carbon import CO2_KG_PER_KWH, co2_kg
from core.models import Device, House
from core.report import COLUMNS, monthly_csv


def read(data: bytes):
    return list(csv.reader(io.StringIO(data.decode("utf-8-sig")), delimiter=";"))


def number(text: str) -> float:
    return float(text.replace(",", "."))


def test_co2_uses_official_factor():
    assert CO2_KG_PER_KWH == 0.469
    assert co2_kg(100) == pytest.approx(46.9)
    assert co2_kg(-10) == pytest.approx(-4.69)  # tasarruf


def test_csv_rows_and_totals():
    house = House([Device("Modem", 10, 24, room="Çalışma odası"), Device("Klima", 1200, 4, room="Salon")])
    data = monthly_csv(house, 2.5)
    assert data.startswith(b"\xef\xbb\xbf")  # Excel Türkçe harfleri doğru göstersin
    rows = read(data)
    assert rows[0] == COLUMNS
    assert rows[1] == ["Klima", "Salon", "1200", "4,00", "7", "144,00", "360,00", "67,54", "95,2"]
    assert rows[2][:2] == ["Modem", "Çalışma odası"]
    total = rows[-1]
    assert total[0] == "Toplam"
    assert number(total[5]) == pytest.approx(house_monthly_kwh(house))
    assert number(total[6]) == pytest.approx(house_monthly_cost(house, 2.5))
    assert number(total[7]) == pytest.approx(co2_kg(house_monthly_kwh(house)), abs=0.01)
    assert all(len(r) == len(COLUMNS) for r in rows)


def test_csv_special_names_are_safe():
    rows = read(monthly_csv(House([Device("=1+1", 10, 1), Device('TV; "salon"', 20, 1)])))
    assert {r[0] for r in rows[1:3]} == {"'=1+1", 'TV; "salon"'}
