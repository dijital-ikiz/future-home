import pytest

from core import auth
from core.storage import Storage


@pytest.fixture
def db(tmp_path):
    return Storage(tmp_path / "test.db")


def test_register_and_login(db):
    user = auth.register(db, " Helin ", "gizli123")
    assert user["username"] == "Helin"
    assert auth.login(db, "helin", "gizli123") == user


def test_password_is_not_stored_as_text(db):
    auth.register(db, "ayse", "gizli123")
    auth.register(db, "veli", "gizli123")
    a, b = db.find_user("ayse"), db.find_user("veli")
    assert "gizli123" not in a["password_hash"]
    assert a["salt"] != b["salt"] and a["password_hash"] != b["password_hash"]


def test_wrong_password_and_unknown_user(db):
    auth.register(db, "helin", "gizli123")
    with pytest.raises(auth.AuthError):
        auth.login(db, "helin", "yanlis123")
    with pytest.raises(auth.AuthError):
        auth.login(db, "kimse", "gizli123")


def test_duplicate_username_rejected(db):
    auth.register(db, "helin", "gizli123")
    with pytest.raises(auth.AuthError):
        auth.register(db, "HELIN", "baska123")


@pytest.mark.parametrize("username, password", [("ab", "gizli123"), ("helin", "123")])
def test_short_values_rejected(db, username, password):
    with pytest.raises(auth.AuthError):
        auth.register(db, username, password)


def test_join_home_with_code(db):
    owner = auth.register(db, "helin", "gizli123")["id"]
    member = auth.register(db, "irem", "gizli123")["id"]
    home = auth.create_own_home(db, owner)
    code = db.get_home(home)["invite_code"]
    assert auth.join_home(db, member, f" {code.lower()} ") == home
    assert [m["role"] for m in db.members_of_home(home)] == ["owner", "member"]
    auth.join_home(db, owner, code)  # sahip kendi koduyla katılırsa rolü düşmez
    assert db.homes_of_user(owner)[0]["role"] == "owner"


def test_invalid_home_code(db):
    user = auth.register(db, "helin", "gizli123")["id"]
    with pytest.raises(auth.AuthError):
        auth.join_home(db, user, "YOK123")
    assert db.homes_of_user(user) == []
