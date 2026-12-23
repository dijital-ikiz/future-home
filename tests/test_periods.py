import pytest

from core.calculator import PERIODS, device_breakdown, house_period_cost, house_period_kwh, room_breakdown, room_lights
from core.models import Device, House


def house():
    return House([
        Device("Klima", 1000, 4, room="Salon"),                       # 4 kWh/gün
        Device("TV", 100, 5, room="Salon"),                           # 0.5 kWh/gün
        Device("Buzdolabı", 100, 24, room="Mutfak"),                  # 2.4 kWh/gün
        Device("Çamaşır", 1000, 1, room="Banyo", days_per_week=3.5),  # 0.5 kWh/gün
    ])


@pytest.mark.parametrize("period, days", [("Günlük", 1), ("Haftalık", 7), ("Aylık", 30), ("Yıllık", 365)])
def test_periods_scale_daily_consumption(period, days):
    assert PERIODS[period] == days
    assert house_period_kwh(house(), days) == pytest.approx(7.4 * days)
    assert house_period_cost(house(), 2.0, days) == pytest.approx(7.4 * days * 2.0)


def test_device_breakdown_keeps_monthly_and_adds_period():
    rows = device_breakdown(house(), 2.0, days=7)
    klima = rows[0]
    assert klima["name"] == "Klima" and klima["room"] == "Salon"
    assert klima["monthly_kwh"] == pytest.approx(120)
    assert klima["kwh"] == pytest.approx(28) and klima["cost"] == pytest.approx(56)


def test_room_breakdown_groups_and_sorts():
    rooms = room_breakdown(house(), 2.0, days=1)
    assert [r["room"] for r in rooms] == ["Salon", "Mutfak", "Banyo"]
    salon = rooms[0]
    assert salon["kwh"] == pytest.approx(4.5) and salon["cost"] == pytest.approx(9.0)
    assert salon["devices"] == ["Klima", "TV"]
    assert sum(r["share_percent"] for r in rooms) == pytest.approx(100)
    assert salon["share_percent"] == pytest.approx(4.5 / 7.4 * 100)


def test_room_breakdown_empty_and_negative_price():
    assert room_breakdown(House()) == []
    with pytest.raises(ValueError):
        room_breakdown(house(), -1)


def test_room_lights_keeps_order_and_turns_off():
    full = house()
    active = House()
    for d in full.devices:
        if d.name != "Klima":
            active.add_device(d)
    rooms = room_lights(full, active, 2.0, days=1)
    assert [r["room"] for r in rooms] == list(dict.fromkeys(d.room for d in full.devices))
    salon = next(r for r in rooms if r["room"] == "Salon")
    assert dict(salon["devices"]) == {"Klima": False, "TV": True}
    assert max(r["light"] for r in rooms) == pytest.approx(1)
    dark = room_lights(full, House())
    assert all(r["light"] == 0 and r["kwh"] == 0 for r in dark)
