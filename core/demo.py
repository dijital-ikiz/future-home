"""Sunum için hazır demo hesapları (Issue #27).

İki kullanıcı aynı evi paylaşır: "demo" evin sahibi, "aile" üyesi.
Şifreleri DEMO_PASSWORD; giriş ekranında yazılıdır.
"""
from __future__ import annotations

from core import auth
from core.models import House
from core.storage import Storage

DEMO_OWNER = "demo"
DEMO_MEMBER = "aile"
DEMO_PASSWORD = "demo123"
DEMO_HOME_NAME = "Demo evi"


def ensure_demo(storage: Storage, house: House) -> int:
    """Demo hesapları yoksa oluşturur, evi `house` ile doldurur; evin id'sini döndürür.

    Hesaplar zaten varsa hiçbir şeyi değiştirmez (demo evindeki değişiklikler korunur).
    """
    owner = storage.find_user(DEMO_OWNER)
    if owner is not None:
        homes = storage.homes_of_user(owner["id"])
        if homes:
            return homes[0]["id"]
        return auth.create_own_home(storage, owner["id"], DEMO_HOME_NAME)
    owner = auth.register(storage, DEMO_OWNER, DEMO_PASSWORD)
    home_id = auth.create_own_home(storage, owner["id"], DEMO_HOME_NAME)
    storage.save_house(home_id, house)
    if storage.find_user(DEMO_MEMBER) is None:
        member = auth.register(storage, DEMO_MEMBER, DEMO_PASSWORD)
        auth.join_home(storage, member["id"], storage.get_home(home_id)["invite_code"])
    return home_id
