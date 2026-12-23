import sqlite3

import pytest

from core import auth
from core.storage import Storage


@pytest.fixture
def db(tmp_path):
    return Storage(tmp_path / "test.db")


def test_change_username(db):
    user = auth.register(db, "ayse", "gizli123")
    auth.register(db, "veli", "gizli123")
    assert auth.change_username(db, user["id"], " Ayşe ") == "Ayşe"
    assert auth.login(db, "Ayşe", "gizli123")["id"] == user["id"]
    with pytest.raises(auth.AuthError, match="alınmış"):
        auth.change_username(db, user["id"], "VELI")
    with pytest.raises(auth.AuthError):
        auth.change_username(db, user["id"], "a")


def test_change_password(db):
    user = auth.register(db, "ayse", "gizli123")
    with pytest.raises(auth.AuthError, match="Mevcut"):
        auth.change_password(db, user["id"], "yanlis", "yeni1234")
    with pytest.raises(auth.AuthError):
        auth.change_password(db, user["id"], "gizli123", "kisa")
    auth.change_password(db, user["id"], "gizli123", "yeni1234")
    assert auth.login(db, "ayse", "yeni1234")["id"] == user["id"]
    with pytest.raises(auth.AuthError):
        auth.login(db, "ayse", "gizli123")


def test_theme_is_saved(db):
    user = auth.register(db, "ayse", "gizli123")
    assert db.get_user(user["id"])["theme"] == "light"
    db.set_theme(user["id"], "dark")
    assert db.get_user(user["id"])["theme"] == "dark"
    with pytest.raises(ValueError):
        db.set_theme(user["id"], "mor")


def test_old_database_gets_theme_column(tmp_path):
    path = tmp_path / "eski.db"
    with sqlite3.connect(path) as conn:  # tema sütunu olmayan eski tablo
        conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE COLLATE NOCASE,"
                     " password_hash TEXT NOT NULL, salt TEXT NOT NULL,"
                     " created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
        conn.execute("INSERT INTO users (username, password_hash, salt) VALUES ('eski', 'x', 'y')")
    db = Storage(path)
    assert db.get_user(1)["theme"] == "light"


def test_leave_home(db):
    owner = auth.register(db, "ayse", "gizli123")
    member = auth.register(db, "veli", "gizli123")
    home = auth.create_own_home(db, owner["id"])
    auth.join_home(db, member["id"], db.get_home(home)["invite_code"])
    with pytest.raises(auth.AuthError, match="sahibi"):
        auth.leave_home(db, owner["id"], home)
    auth.leave_home(db, member["id"], home)
    assert db.homes_of_user(member["id"]) == []
    with pytest.raises(auth.AuthError):
        auth.leave_home(db, member["id"], home)
