import pytest

from core.models import Device, House
from core.scenarios import change_hours, replace_device
from charts import breakdown_chart, scenario_device_chart


def make_house():
    house = House()
    house.add_device(Device("Klima", 1200, 4))
    house.add_device(Device("Akkor ampul", 60, 5))
    return house


def test_breakdown_chart_biggest_on_top():
    bar = breakdown_chart(make_house()).data[0]
    # Plotly yatay çubukta son eleman en üstte çizilir
    assert list(bar.y) == ["Akkor ampul", "Klima"]
    assert list(bar.x) == [9.0, 144.0]


def test_scenario_chart_hours_change():
    house = make_house()
    new = change_hours(house, "Klima", new_hours=2)
    scenario_bar, current_bar = scenario_device_chart(house, new).data
    assert current_bar.name == "Mevcut" and scenario_bar.name == "Senaryo"
    assert dict(zip(current_bar.y, current_bar.x))["Klima"] == 144.0
    assert dict(zip(scenario_bar.y, scenario_bar.x))["Klima"] == 72.0


def test_scenario_chart_replace_label():
    house = make_house()
    new = replace_device(house, "Akkor ampul", Device("LED ampul", 9, 5))
    scenario_bar, current_bar = scenario_device_chart(house, new).data
    assert "Akkor ampul → LED ampul" in list(current_bar.y)
    assert dict(zip(scenario_bar.y, scenario_bar.x))["Akkor ampul → LED ampul"] == pytest.approx(1.35)
    