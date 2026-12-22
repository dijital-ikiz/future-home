import pytest

from core.models import Device, House
from core.scenarios import change_hours, compare, device_comparison, replace_device


@pytest.fixture
def house():
    return House([Device("Klima", 1000, 4), Device("Ampul", 60, 5)])


def test_reduce_hours_saves_energy(house):
    new = change_hours(house, "Klima", delta_hours=-2)
    assert new.get_device("Klima").hours_per_day == 2
    assert house.get_device("Klima").hours_per_day == 4  # orijinal değişmez
    c = compare(house, new, unit_price=2)
    assert c.kwh_diff == pytest.approx(-60)
    assert c.cost_diff == pytest.approx(-120)
    assert c.percent_change == pytest.approx(-60 / 129 * 100)


def test_hours_are_clamped(house):
    assert change_hours(house, "Klima", delta_hours=-10).get_device("Klima").hours_per_day == 0
    assert change_hours(house, "Klima", new_hours=30).get_device("Klima").hours_per_day == 24


def test_change_hours_needs_exactly_one_argument(house):
    with pytest.raises(ValueError):
        change_hours(house, "Klima")
    with pytest.raises(ValueError):
        change_hours(house, "Klima", new_hours=1, delta_hours=1)


def test_replace_device_keeps_hours(house):
    new = replace_device(house, "Ampul", Device("LED", 9, 3))
    led = new.get_device("LED")
    assert led.hours_per_day == 5
    assert [d.name for d in new.devices] == ["Klima", "LED"]
    c = device_comparison(house, new, "Ampul", "LED", unit_price=1)
    assert c.kwh_diff == pytest.approx((9 - 60) * 5 * 30 / 1000)


def test_replace_device_own_hours_and_duplicate_name(house):
    new = replace_device(house, "Ampul", Device("LED", 9, 2), keep_hours=False)
    assert new.get_device("LED").hours_per_day == 2
    with pytest.raises(ValueError):
        replace_device(house, "Ampul", Device("Klima", 1, 1))


def test_unknown_device_and_empty_house():
    with pytest.raises(KeyError):
        change_hours(House(), "Klima", delta_hours=-1)
    assert compare(House(), House()).percent_change == 0


def test_comparison_to_dict(house):
    d = compare(house, change_hours(house, "Klima", new_hours=0), unit_price=2).to_dict()
    assert d["new_kwh"] == pytest.approx(9)
    assert d["kwh_diff"] == pytest.approx(-120)
    assert d["cost_diff"] == pytest.approx(-240)
