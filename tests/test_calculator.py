import pytest

from core.calculator import (
    device_breakdown, daily_kwh, house_daily_kwh, house_monthly_cost, house_monthly_kwh,
    monthly_cost, monthly_kwh,
)
from core.models import Device, House


def test_single_device():
    klima = Device("Klima", power_w=1000, hours_per_day=4)
    assert daily_kwh(klima) == pytest.approx(4)
    assert monthly_kwh(klima) == pytest.approx(120)
    assert monthly_cost(klima, unit_price=2) == pytest.approx(240)


def test_edge_hours():
    assert monthly_kwh(Device("Kapalı", 500, 0)) == 0
    assert daily_kwh(Device("Sürekli", 100, 24)) == pytest.approx(2.4)


def test_empty_house():
    assert house_monthly_kwh(House()) == 0
    assert house_monthly_cost(House()) == 0
    assert device_breakdown(House()) == []


def test_house_totals_and_breakdown():
    house = House([Device("Klima", 1000, 4), Device("Ampul", 10, 5)])
    assert house_monthly_kwh(house) == pytest.approx(121.5)
    assert house_monthly_cost(house, 2) == pytest.approx(243)
    rows = device_breakdown(house, 2)
    assert rows[0]["name"] == "Klima"
    assert sum(r["share_percent"] for r in rows) == pytest.approx(100)


def test_zero_total_has_zero_share():
    rows = device_breakdown(House([Device("Kapalı", 100, 0)]))
    assert rows[0]["share_percent"] == 0.0


def test_negative_price_rejected():
    with pytest.raises(ValueError):
        monthly_cost(Device("X", 100, 1), unit_price=-1)


def test_house_daily_total():
    house = House([Device("Klima", 1000, 4), Device("Ampul", 10, 5)])
    assert house_daily_kwh(house) == pytest.approx(4.05)
    assert house_daily_kwh(House()) == 0
