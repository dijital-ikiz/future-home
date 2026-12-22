import sqlite3

import pytest

from core.calculator import daily_kwh, house_monthly_kwh
from core.models import Device, House
from core.storage import DEFAULT_ROOMS, Storage


@pytest.fixture
def db(tmp_path):
    return Storage(tmp_path / "test.db")


def sample_house():
    return House([
        Device("Klima", 1200, 4, room="Salon"),
        Device("Çamaşır makinesi", 1000, 1, room="Banyo", days_per_week=3),
        Device("Modem", 10, 24),  # oda verilmedi -> "Diğer"
    ])


def test_save_and_load_keep_everything_in_order(db):
    home = db.create_home("Evim")
    db.save_house(home, sample_house())
    loaded = db.load_house(home)
    assert loaded == sample_house()
    assert [d.name for d in loaded.devices] == ["Klima", "Çamaşır makinesi", "Modem"]


def test_data_survives_new_connection(tmp_path):
    path = tmp_path / "kalici.db"
    home = Storage(path).create_home()
    Storage(path).save_house(home, sample_house())
    assert Storage(path).load_house(home) == sample_house()  # "uygulama yeniden başladı"


def test_new_home_has_default_rooms_and_unique_codes(db):
    a, b = db.create_home("A"), db.create_home("B")
    assert db.list_rooms(a) == DEFAULT_ROOMS
    code_a, code_b = db.get_home(a)["invite_code"], db.get_home(b)["invite_code"]
    assert code_a != code_b and len(code_a) == 6
    assert db.find_home_by_code(code_a.lower()) == a
    assert db.find_home_by_code("YOK123") is None


def test_unknown_room_is_created_on_save(db):
    home = db.create_home()
    db.save_house(home, House([Device("Akvaryum", 50, 24, room="Balkon")]))
    assert "Balkon" in db.list_rooms(home)
    db.add_room(home, "Balkon")  # aynı oda ikinci kez eklenmez
    assert db.list_rooms(home).count("Balkon") == 1


def test_homes_are_separate(db):
    a, b = db.create_home("A"), db.create_home("B")
    db.save_house(a, sample_house())
    assert db.load_house(b).devices == []


def test_save_replaces_old_devices(db):
    home = db.create_home()
    db.save_house(home, sample_house())
    db.save_house(home, House([Device("TV", 100, 5)]))
    assert [d.name for d in db.load_house(home).devices] == ["TV"]


def test_failed_save_changes_nothing(db, monkeypatch):
    home = db.create_home()
    db.save_house(home, sample_house())
    broken = House([Device("TV", 100, 5)])
    broken.devices.append(Device("TV", 50, 1))  # aynı ad -> veritabanı reddeder
    with pytest.raises(sqlite3.IntegrityError):
        db.save_house(home, broken)
    assert db.load_house(home) == sample_house()


def test_unknown_home_and_empty_names(db):
    with pytest.raises(KeyError):
        db.load_house(999)
    with pytest.raises(ValueError):
        db.create_home("  ")
    with pytest.raises(ValueError):
        db.add_room(db.create_home(), "")


def test_first_home_id(db):
    assert db.first_home_id() is None
    home = db.create_home()
    assert db.first_home_id() == home


def test_members_and_roles(db):
    home = db.create_home()
    with db._connect() as conn:
        uid = conn.execute("INSERT INTO users (username, password_hash, salt) VALUES ('irem', 'x', 'y')").lastrowid
    db.add_member(home, uid, "owner")
    assert db.homes_of_user(uid)[0]["role"] == "owner"
    assert db.members_of_home(home)[0]["username"] == "irem"
    with pytest.raises(ValueError):
        db.add_member(home, uid, "admin")


# --- Modeldeki yeni alanlar ---------------------------------------------------

def test_days_per_week_scales_consumption():
    every_day = Device("Çamaşır", 1000, 1)
    three_days = Device("Çamaşır", 1000, 1, days_per_week=3)
    assert daily_kwh(every_day) == pytest.approx(1.0)
    assert daily_kwh(three_days) == pytest.approx(3 / 7)
    assert house_monthly_kwh(House([three_days])) == pytest.approx(30 * 3 / 7)


@pytest.mark.parametrize("days", [-1, 8])
def test_invalid_days_per_week(days):
    with pytest.raises(ValueError):
        Device("X", 100, 1, days_per_week=days)


def test_room_defaults_and_json_roundtrip(tmp_path):
    house = House([Device("Lamba", 10, 5, room="  "), Device("TV", 100, 5, room="Salon", days_per_week=5)])
    assert house.devices[0].room == "Diğer"
    path = tmp_path / "ev.json"
    house.save_json(path)
    assert House.load_json(path) == house


def test_replaced_device_keeps_room_and_days():
    from core.scenarios import replace_device
    house = House([Device("Akkor ampul", 60, 5, room="Salon", days_per_week=5)])
    new_house = replace_device(house, "Akkor ampul", Device("LED ampul", 9, 5))
    led = new_house.get_device("LED ampul")
    assert (led.room, led.days_per_week) == ("Salon", 5)
