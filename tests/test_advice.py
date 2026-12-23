"""Akıllı öneriler: geri ödeme, üç zamanlı tarife, bekleme, bütçe (Issue #29)."""

import json
from pathlib import Path

import pytest

from ai.advisor import build_advice_prompt
from core.advice import budget_plan, payback_months, shift_advice, standby_advice, zone_of
from core.calculator import house_monthly_cost
from core.models import Device, House
from core.storage import Storage
from core.suggestions import all_suggestions

DATA = json.loads((Path(__file__).parent.parent / "data" / "devices.json").read_text(encoding="utf-8"))
LIBRARY = {d["name"]: d for d in DATA["devices"]}
PRICES = {n: d["price_tl"] for n, d in LIBRARY.items() if "price_tl" in d}
TARIFF = {"day": 2.5, "peak": 4.0, "night": 1.5}


def house():
    return House([
        Device("Klima (inverter olmayan)", 1200, 4),  # 144 kWh/ay
        Device("Buzdolabı (eski)", 200, 8),           # 48
        Device("Akkor ampul", 60, 5),                 # 9
        Device("Televizyon", 100, 5),                 # 15
        Device("Çamaşır makinesi", 1000, 1),          # 30
    ])


def test_payback_uses_yearly_saving():
    # ayda 30 TL = günde 1 TL = yılda 365 TL
    assert payback_months(365, 30) == pytest.approx(12)
    assert payback_months(0, 30) == 0
    assert payback_months(100, 0) is None
    with pytest.raises(ValueError):
        payback_months(-1, 30)


@pytest.mark.parametrize("hour,zone", [(6, "day"), (16, "day"), (17, "peak"), (21, "peak"),
                                       (22, "night"), (0, "night"), (5, "night")])
def test_zone_boundaries(hour, zone):
    assert zone_of(hour) == zone


def test_shift_only_machines_to_night():
    h = house()
    h.add_device(Device("Saç kurutma makinesi", 1800, 0.5))
    a = shift_advice(h, TARIFF, "peak")
    assert a.devices == ["Çamaşır makinesi"]
    assert a.monthly_saving == pytest.approx(30 * 2.5)
    assert shift_advice(h, TARIFF, "night") is None
    assert shift_advice(House([Device("Modem", 10, 24)]), TARIFF, "peak") is None


def test_standby_counts_idle_hours_and_renamed_devices():
    a = standby_advice(House([Device("Televizyon", 100, 4), Device("Salon Televizyon", 100, 24),
                              Device("Modem", 10, 24)]), LIBRARY, 2.0)
    assert a.devices == ["Televizyon"]  # 24 saat açık olan beklemede kalmaz, modem listede yok
    assert a.kwh == pytest.approx(3 * 20 / 1000 * 30)
    assert a.monthly_saving == pytest.approx(a.kwh * 2)
    assert standby_advice(House([Device("Televizyon 2", 80, 4)]), LIBRARY).devices == ["Televizyon 2"]


def test_all_suggestions_keeps_both_kinds_and_skips_taken():
    klima = [s for s in all_suggestions(house(), LIBRARY) if s.device_name.startswith("Klima")]
    assert {bool(s.new_device) for s in klima} == {True, False}
    names = [s.new_device.name for s in all_suggestions(house(), LIBRARY, taken_names={"LED ampul"}) if s.new_device]
    assert "LED ampul" not in names


def test_budget_already_met_has_no_steps():
    plan = budget_plan(house(), LIBRARY, 10_000, prices=PRICES)
    assert plan.steps == [] and plan.reached and plan.final_cost == plan.current_cost


def test_budget_reaches_target_with_cheap_steps_first():
    h = house()
    plan = budget_plan(h, LIBRARY, 500, 2.5, PRICES)
    assert plan.reached and plan.final_cost <= 500
    assert all((s.price or 0) < 1000 for s in plan.steps)  # klima / buzdolabı almaya gerek yok
    assert house_monthly_cost(plan.new_house, 2.5) == pytest.approx(plan.final_cost)
    assert plan.current_cost - sum(s.saving for s in plan.steps) == pytest.approx(plan.final_cost)
    assert h.get_device("Klima (inverter olmayan)").hours_per_day == 4  # verilen ev değişmez


def test_budget_has_no_redundant_step():
    plan = budget_plan(house(), LIBRARY, 525, 2.5, PRICES)
    slack = plan.target - plan.final_cost
    assert plan.reached and all(s.saving > slack for s in plan.steps)


def test_budget_unreachable_returns_best_effort():
    plan = budget_plan(house(), LIBRARY, 10, 2.5, PRICES)
    assert not plan.reached and plan.final_cost < plan.current_cost
    assert plan.investment == sum(PRICES.values())
    assert plan.new_house.get_device("Klima (inverter)").hours_per_day == 2  # en fazla yarıya iner


def test_budget_two_bulbs_do_not_clash():
    h = House([Device("Akkor ampul", 60, 5), Device("Floresan (tasarruflu) ampul", 15, 5)])
    plan = budget_plan(h, LIBRARY, 0, 2.5, PRICES)
    assert [d.name for d in plan.new_house.devices].count("LED ampul") == 1


def test_settings_saved_per_home(tmp_path):
    s = Storage(tmp_path / "t.db")
    a, b = s.create_home("A"), s.create_home("B")
    s.set_setting(a, "budget", 500)
    s.set_setting(a, "budget", 450)
    assert Storage(tmp_path / "t.db").get_settings(a) == {"budget": 450.0}
    assert s.get_settings(b) == {}


def test_advice_prompt_contains_facts():
    prompt = build_advice_prompt(["LED ampul: ayda 19 TL"])
    assert "LED ampul: ayda 19 TL" in prompt and "Yeni sayı hesaplama" in prompt
