"""Ev halkı alanı: katılma tarihi ve kişi başı tüketim."""

import sqlite3

import pytest

from account import home_labels
from core import auth
from core.calculator import per_person
from core.models import Device, House
from core.storage import Storage


def test_per_person():
    assert per_person(708, 2) == 354
    with pytest.raises(ValueError):
        per_person(708, 0)


def test_joined_at_is_saved_and_kept(tmp_path):
    db = Storage(tmp_path / "t.db")
    user = auth.register(db, "ayse", "gizli123")
    home = auth.create_own_home(db, user["id"], "Evim")
    assert db.members_of_home(home)[0]["joined_at"]
    with db._connect() as conn:
        conn.execute("UPDATE home_members SET joined_at = '2020-01-02 00:00:00'")
    db.add_member(home, user["id"], "member")  # rol değişse de katılma tarihi korunur
    member = db.members_of_home(home)[0]
    assert (member["role"], member["joined_at"][:10]) == ("member", "2020-01-02")


def test_old_database_gets_joined_at_column(tmp_path):
    path = tmp_path / "eski.db"
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE home_members (home_id INTEGER NOT NULL, user_id INTEGER NOT NULL, role TEXT NOT NULL,
                                   PRIMARY KEY (home_id, user_id));
        INSERT INTO home_members VALUES (1, 1, 'owner');
    """)
    conn.close()
    db = Storage(path)
    with db._connect() as c:
        row = c.execute("SELECT role, joined_at FROM home_members").fetchone()
    assert (row["role"], row["joined_at"]) == ("owner", None)


def test_homes_with_same_name_get_unique_labels():
    homes = [{"id": 1, "name": "Evim", "invite_code": "AAA222"}, {"id": 2, "name": "Evim", "invite_code": "BBB333"},
             {"id": 3, "name": "Yazlık", "invite_code": "CCC444"}]
    assert home_labels(homes) == {1: "Evim (AAA222)", 2: "Evim (BBB333)", 3: "Yazlık"}


def test_rename_and_delete_home(tmp_path):
    db = Storage(tmp_path / "t.db")
    owner, member = (auth.register(db, n, "gizli123") for n in ("ayse", "veli"))
    home, other = (auth.create_own_home(db, owner["id"], "Evim") for _ in range(2))
    db.save_house(home, House([Device("Modem", 10, 24)]))
    db.save_house(other, House([Device("Televizyon", 100, 5)]))
    db.set_setting(home, "budget", 500)
    auth.join_home(db, member["id"], db.get_home(home)["invite_code"])

    assert auth.rename_home(db, owner["id"], home, " Yazlık ") == "Yazlık"
    assert db.get_home(home)["name"] == "Yazlık"
    with pytest.raises(auth.AuthError, match="boş"):
        auth.rename_home(db, owner["id"], home, "  ")
    for action in (lambda: auth.rename_home(db, member["id"], home, "X"),
                   lambda: auth.delete_home(db, member["id"], home)):
        with pytest.raises(auth.AuthError, match="sahibi"):
            action()
    with pytest.raises(auth.AuthError, match="üyeler"):
        auth.delete_home(db, owner["id"], home)

    auth.leave_home(db, member["id"], home)
    auth.delete_home(db, owner["id"], home)
    assert [h["id"] for h in db.homes_of_user(owner["id"])] == [other]
    assert [d.name for d in db.load_house(other).devices] == ["Televizyon"]  # öteki ev etkilenmez
    with db._connect() as conn:
        for table in ("rooms", "devices", "home_settings", "home_members"):
            assert conn.execute(f"SELECT COUNT(*) FROM {table} WHERE home_id = ?", (home,)).fetchone()[0] == 0
