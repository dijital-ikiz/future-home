import pytest

from core.models import Device, House


@pytest.fixture
def house():
    return House([Device("Klima", 1000, 4), Device("Ampul", 60, 5)])


@pytest.mark.parametrize("name, power_w, hours", [
    ("", 100, 1),
    ("   ", 100, 1),
    ("X", -1, 1),
    ("X", 100, -0.5),
    ("X", 100, 24.5),
])
def test_invalid_device_rejected(name, power_w, hours):
    with pytest.raises(ValueError):
        Device(name, power_w, hours)


def test_boundary_values_accepted():
    Device("Kapalı", 0, 0)
    Device("Sürekli", 100, 24)


def test_add_and_remove_device(house):
    house.add_device(Device("TV", 100, 3))
    assert house.get_device("TV").power_w == 100
    house.remove_device("TV")
    with pytest.raises(KeyError):
        house.get_device("TV")


def test_duplicate_name_rejected(house):
    with pytest.raises(ValueError):
        house.add_device(Device("Klima", 500, 1))
    with pytest.raises(ValueError):
        house.update_device("Ampul", name="Klima")


def test_update_device_and_rename(house):
    house.update_device("Ampul", name="LED", power_w=9)
    led = house.get_device("LED")
    assert (led.power_w, led.hours_per_day) == (9, 5)


def test_invalid_update_leaves_device_unchanged(house):
    with pytest.raises(ValueError):
        house.update_device("Klima", hours_per_day=25)
    assert house.get_device("Klima").hours_per_day == 4


def test_json_round_trip(house, tmp_path):
    path = tmp_path / "ev.json"
    house.save_json(path)
    assert House.load_json(path) == house
