import pytest

from core import auth
from core.demo import DEMO_MEMBER, DEMO_OWNER, DEMO_PASSWORD, ensure_demo
from core.models import Device, House
from core.storage import Storage


@pytest.fixture
def db(tmp_path):
    return Storage(tmp_path / "test.db")


def test_demo_accounts_share_one_home(db):
    home = ensure_demo(db, House([Device("TV", 100, 5, room="Salon")]))
    owner = auth.login(db, DEMO_OWNER, DEMO_PASSWORD)
    member = auth.login(db, DEMO_MEMBER, DEMO_PASSWORD)
    assert db.homes_of_user(owner["id"])[0]["role"] == "owner"
    assert db.homes_of_user(member["id"])[0]["role"] == "member"
    assert db.homes_of_user(member["id"])[0]["id"] == home
    assert [d.name for d in db.load_house(home).devices] == ["TV"]


def test_demo_is_created_once_and_keeps_changes(db):
    home = ensure_demo(db, House([Device("TV", 100, 5)]))
    db.save_house(home, House([Device("Lamba", 10, 3)]))  # kullanıcı demo evini değiştirdi
    assert ensure_demo(db, House([Device("TV", 100, 5)])) == home
    assert [d.name for d in db.load_house(home).devices] == ["Lamba"]
    assert len(db.members_of_home(home)) == 2
