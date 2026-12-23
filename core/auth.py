"""Kayıt, giriş ve eve katılma (Issue #27).

Şifreler düz metin saklanmaz: her kullanıcı için rastgele bir tuz üretilir ve
şifre PBKDF2-HMAC-SHA256 ile özetlenir.

Not: Bu, demo için yeterli bir giriş sistemidir; gerçek ürün güvenliği değildir
(deneme sınırı, şifre sıfırlama ve oturum süresi yoktur).
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3

from core.storage import Storage

ITERATIONS = 600_000
MIN_USERNAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 6


class AuthError(ValueError):
    """Kullanıcıya gösterilebilecek kayıt, giriş veya katılma hatası."""


def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                               bytes.fromhex(salt), ITERATIONS).hex()


def register(storage: Storage, username: str, password: str) -> dict:
    """Yeni kullanıcı oluşturur ve {"id", "username"} döndürür."""
    username = _check_username(username)
    if len(password) < MIN_PASSWORD_LENGTH:
        raise AuthError(f"Şifre en az {MIN_PASSWORD_LENGTH} karakter olmalı.")
    salt = secrets.token_hex(16)
    try:
        user_id = storage.create_user(username, _hash(password, salt), salt)
    except sqlite3.IntegrityError as exc:
        raise AuthError("Bu kullanıcı adı alınmış.") from exc
    return {"id": user_id, "username": username}


def login(storage: Storage, username: str, password: str) -> dict:
    """Bilgiler doğruysa {"id", "username"} döndürür, değilse AuthError verir."""
    user = storage.find_user(username.strip())
    # Hangisinin yanlış olduğu bilerek söylenmez.
    if user is None or not hmac.compare_digest(_hash(password, user["salt"]), user["password_hash"]):
        raise AuthError("Kullanıcı adı veya şifre hatalı.")
    return {"id": user["id"], "username": user["username"]}


def create_own_home(storage: Storage, user_id: int, name: str = "Evim") -> int:
    """Kullanıcının sahibi olduğu yeni bir ev oluşturur."""
    home_id = storage.create_home(name)
    storage.add_member(home_id, user_id, "owner")
    return home_id


def join_home(storage: Storage, user_id: int, invite_code: str) -> int:
    """Ev koduyla eve üye olarak katılır. Zaten üyeyse rolü değişmez."""
    home_id = storage.find_home_by_code(invite_code)
    if home_id is None:
        raise AuthError("Geçersiz ev kodu.")
    if not any(h["id"] == home_id for h in storage.homes_of_user(user_id)):
        storage.add_member(home_id, user_id, "member")
    return home_id


# --- Profil (kullanıcı adı, şifre, evden ayrılma) ---------------------------
def _check_username(username: str) -> str:
    username = username.strip()
    if len(username) < MIN_USERNAME_LENGTH:
        raise AuthError(f"Kullanıcı adı en az {MIN_USERNAME_LENGTH} karakter olmalı.")
    return username


def change_username(storage: Storage, user_id: int, new_username: str) -> str:
    """Kullanıcı adını değiştirir ve yeni adı döndürür."""
    new_username = _check_username(new_username)
    try:
        storage.set_username(user_id, new_username)
    except sqlite3.IntegrityError as exc:
        raise AuthError("Bu kullanıcı adı alınmış.") from exc
    return new_username


def change_password(storage: Storage, user_id: int, current: str, new: str) -> None:
    """Mevcut şifre doğruysa şifreyi değiştirir."""
    user = storage.find_user(storage.get_user(user_id)["username"])
    if not hmac.compare_digest(_hash(current, user["salt"]), user["password_hash"]):
        raise AuthError("Mevcut şifre hatalı.")
    if len(new) < MIN_PASSWORD_LENGTH:
        raise AuthError(f"Yeni şifre en az {MIN_PASSWORD_LENGTH} karakter olmalı.")
    salt = secrets.token_hex(16)
    storage.set_password(user_id, _hash(new, salt), salt)


def leave_home(storage: Storage, user_id: int, home_id: int) -> None:
    """Üye evden ayrılır. Evin sahibi ayrılamaz (ev sahipsiz kalmasın diye)."""
    role = next((h["role"] for h in storage.homes_of_user(user_id) if h["id"] == home_id), None)
    if role is None:
        raise AuthError("Bu evin üyesi değilsiniz.")
    if role == "owner":
        raise AuthError("Evin sahibi evden ayrılamaz.")
    storage.remove_member(home_id, user_id)


def _check_owner(storage: Storage, user_id: int, home_id: int) -> None:
    if not any(h["id"] == home_id and h["role"] == "owner" for h in storage.homes_of_user(user_id)):
        raise AuthError("Bunu yalnızca evin sahibi yapabilir.")


def rename_home(storage: Storage, user_id: int, home_id: int, name: str) -> str:
    """Evin adını değiştirir ve yeni adı döndürür. Yalnızca evin sahibi yapabilir."""
    _check_owner(storage, user_id, home_id)
    name = name.strip()
    if not name:
        raise AuthError("Ev adı boş olamaz.")
    storage.rename_home(home_id, name)
    return name


def delete_home(storage: Storage, user_id: int, home_id: int) -> None:
    """Evi siler. Yalnızca sahibi, evde başka üye yokken silebilir (kimsenin evi habersiz silinmesin)."""
    _check_owner(storage, user_id, home_id)
    if len(storage.members_of_home(home_id)) > 1:
        raise AuthError("Evde başka üyeler var. Ev, üyeler ayrıldıktan sonra silinebilir.")
    storage.delete_home(home_id)
