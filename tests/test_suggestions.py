import pytest

from core.calculator import house_monthly_kwh
from core.models import Device, House
from core.suggestions import apply_suggestion, suggest_scenarios

LIBRARY = {
    "LED ampul": {"power_w": 9, "hours_per_day": 5},
    "Klima (inverter)": {"power_w": 900, "hours_per_day": 4},
}


def house():
    return House([
        Device("Klima (inverter olmayan)", 1200, 4),
        Device("Akkor ampul", 60, 5),
        Device("Modem", 10, 24),
    ])


def test_best_saving_first_and_one_per_device():
    result = suggest_scenarios(house(), LIBRARY)
    savings = [s.comparison.kwh_diff for s in result]
    assert savings == sorted(savings)  # en çok tasarruf (en negatif) başta
    assert result[0].device_name == "Klima (inverter olmayan)"
    assert len({s.device_name for s in result}) == len(result)


def test_always_on_devices_get_no_hours_suggestion():
    result = suggest_scenarios(house(), LIBRARY)
    assert "Modem" not in [s.device_name for s in result]


def test_replacement_keeps_hours_and_matches_comparison():
    h = house()
    led = next(s for s in suggest_scenarios(h, LIBRARY) if s.device_name == "Akkor ampul")
    new_house = apply_suggestion(h, led)
    assert new_house.get_device("LED ampul").hours_per_day == 5
    assert house_monthly_kwh(new_house) == pytest.approx(led.comparison.new_kwh)
    assert h.get_device("Akkor ampul")  # verilen ev değişmez


def test_hours_suggestion_reduces_one_hour():
    h = House([Device("Televizyon", 100, 5)])
    (s,) = suggest_scenarios(h, {})
    assert s.new_hours == 4
    assert s.comparison.kwh_diff == pytest.approx(-3.0)  # 100 W x 1 saat x 30 gün


def test_no_suggestion_when_nothing_to_save():
    h = House([Device("Ütü", 2000, 0.5), Device("Modem", 10, 24)])
    assert suggest_scenarios(h, LIBRARY) == []


def test_skips_replacement_if_name_already_exists():
    h = House([Device("Akkor ampul", 60, 1), Device("LED ampul", 9, 1)])
    assert suggest_scenarios(h, LIBRARY) == []
