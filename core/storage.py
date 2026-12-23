"""Kalıcı veri katmanı (Issue #26).

Evler, odalar ve cihazlar SQLite veritabanında saklanır; böylece uygulama
yeniden başlatılınca bilgiler kaybolmaz. SQLite Python ile birlikte gelir,
ek kurulum gerekmez ve tüm veri tek bir dosyada durur.

Tablolar:
    users         kullanıcılar (giriş, Issue #27)
    homes         evler; her evin paylaşım için bir davet kodu vardır
    home_members  hangi kullanıcının hangi evde olduğu (sahip / üye)
    rooms         evin odaları
    devices       cihazlar; her cihaz bir eve ve bir odaya bağlıdır
    home_settings evin ayarları (birim fiyat, tarife, bütçe hedefi, cihaz fiyatları)

Bu modül hesap yapmaz; yalnızca kaydeder ve okur.
"""
from __future__ import annotations

import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from core.models import DEFAULT_ROOM, Device, House

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "future_home.db"
DEFAULT_ROOMS = ["Salon", "Mutfak", "Yatak odası", "Banyo", "Çalışma odası"]
ROLES = ("owner", "member")
THEMES = ("light", "dark")  # arayüz teması (açık / koyu)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY,
    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    salt          TEXT NOT NULL,
    theme         TEXT NOT NULL DEFAULT 'light',
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS homes (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    invite_code TEXT NOT NULL UNIQUE,
    created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS home_members (
    home_id INTEGER NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role    TEXT NOT NULL CHECK (role IN ('owner', 'member')),
    joined_at TEXT,
    PRIMARY KEY (home_id, user_id)
);
CREATE TABLE IF NOT EXISTS rooms (
    id      INTEGER PRIMARY KEY,
    home_id INTEGER NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
    name    TEXT NOT NULL,
    UNIQUE (home_id, name)
);
CREATE TABLE IF NOT EXISTS devices (
    id            INTEGER PRIMARY KEY,
    home_id       INTEGER NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
    room_id       INTEGER NOT NULL REFERENCES rooms(id),
    position      INTEGER NOT NULL,
    name          TEXT NOT NULL,
    power_w       REAL NOT NULL,
    hours_per_day REAL NOT NULL,
    days_per_week REAL NOT NULL DEFAULT 7,
    UNIQUE (home_id, name)
);
CREATE TABLE IF NOT EXISTS home_settings (
    home_id INTEGER NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
    key     TEXT NOT NULL,
    value   REAL NOT NULL,
    PRIMARY KEY (home_id, key)
);
"""


class Storage:
    """SQLite veritabanına erişim. Her işlem kendi bağlantısını açıp kapatır."""

    def __init__(self, path: str | Path = DEFAULT_DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)
            # Eski veritabanlarında tema sütunu yoksa ekle (veriler korunur)
            columns = {row["name"] for row in conn.execute("PRAGMA table_info(users)")}
            if "theme" not in columns:
                conn.execute("ALTER TABLE users ADD COLUMN theme TEXT NOT NULL DEFAULT 'light'")
            # Eski üyeliklerin katılma tarihi bilinmediği için boş kalır
            columns = {row["name"] for row in conn.execute("PRAGMA table_info(home_members)")}
            if "joined_at" not in columns:
                conn.execute("ALTER TABLE home_members ADD COLUMN joined_at TEXT")

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            with conn:  # hata olursa işlem geri alınır
                yield conn
        finally:
            conn.close()

    # --- Evler -----------------------------------------------------------
    def create_home(self, name: str = "Evim", rooms: list[str] | None = None) -> int:
        """Yeni ev oluşturur (varsayılan odalarıyla) ve kimliğini döndürür."""
        if not str(name).strip():
            raise ValueError("Ev adı boş olamaz.")
        with self._connect() as conn:
            cur = conn.execute("INSERT INTO homes (name, invite_code) VALUES (?, ?)",
                               (name.strip(), self._new_invite_code(conn)))
            home_id = cur.lastrowid
            for room in rooms if rooms is not None else DEFAULT_ROOMS:
                conn.execute("INSERT OR IGNORE INTO rooms (home_id, name) VALUES (?, ?)",
                             (home_id, room.strip()))
        return home_id

    def get_home(self, home_id: int) -> dict:
        with self._connect() as conn:
            row = conn.execute("SELECT id, name, invite_code FROM homes WHERE id = ?",
                               (home_id,)).fetchone()
        if row is None:
            raise KeyError(f"{home_id} numaralı ev bulunamadı.")
        return dict(row)

    def rename_home(self, home_id: int, name: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE homes SET name = ? WHERE id = ?", (name, home_id))

    def delete_home(self, home_id: int) -> None:
        """Evi odaları, cihazları, ayarları ve üyelikleriyle birlikte siler (geri alınamaz)."""
        with self._connect() as conn:
            conn.execute("DELETE FROM homes WHERE id = ?", (home_id,))

    def first_home_id(self) -> int | None:
        """Kayıtlı ilk evin kimliği; hiç ev yoksa None (girişsiz kullanım için)."""
        with self._connect() as conn:
            row = conn.execute("SELECT id FROM homes ORDER BY id LIMIT 1").fetchone()
        return row["id"] if row else None

    def find_home_by_code(self, invite_code: str) -> int | None:
        with self._connect() as conn:
            row = conn.execute("SELECT id FROM homes WHERE invite_code = ?",
                               (invite_code.strip().upper(),)).fetchone()
        return row["id"] if row else None

    @staticmethod
    def _new_invite_code(conn) -> str:
        """Kolay okunur 6 karakterlik davet kodu (karışan 0/O, 1/I harfleri yok)."""
        alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        while True:
            code = "".join(secrets.choice(alphabet) for _ in range(6))
            if not conn.execute("SELECT 1 FROM homes WHERE invite_code = ?", (code,)).fetchone():
                return code

    # --- Kullanıcılar (core/auth.py kullanır) ------------------------------
    def create_user(self, username: str, password_hash: str, salt: str) -> int:
        """Kullanıcı ekler; ad alınmışsa sqlite3.IntegrityError verir."""
        with self._connect() as conn:
            return conn.execute("INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                                (username, password_hash, salt)).lastrowid

    def find_user(self, username: str) -> dict | None:
        with self._connect() as conn:
            row = conn.execute("SELECT id, username, password_hash, salt FROM users WHERE username = ?",
                               (username,)).fetchone()
        return dict(row) if row else None

    def get_user(self, user_id: int) -> dict:
        """Kullanıcının herkese açık bilgileri (şifre özeti hariç)."""
        with self._connect() as conn:
            row = conn.execute("SELECT id, username, theme, created_at FROM users WHERE id = ?",
                               (user_id,)).fetchone()
        if row is None:
            raise KeyError(f"{user_id} numaralı kullanıcı bulunamadı.")
        return dict(row)

    def set_username(self, user_id: int, username: str) -> None:
        """Kullanıcı adını değiştirir; ad alınmışsa sqlite3.IntegrityError verir."""
        with self._connect() as conn:
            conn.execute("UPDATE users SET username = ? WHERE id = ?", (username, user_id))

    def set_password(self, user_id: int, password_hash: str, salt: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
                         (password_hash, salt, user_id))

    def set_theme(self, user_id: int, theme: str) -> None:
        if theme not in THEMES:
            raise ValueError(f"Tema {THEMES} içinden biri olmalı.")
        with self._connect() as conn:
            conn.execute("UPDATE users SET theme = ? WHERE id = ?", (theme, user_id))

    # --- Üyelik (Issue #27 bunları kullanır) -------------------------------
    def add_member(self, home_id: int, user_id: int, role: str = "member") -> None:
        if role not in ROLES:
            raise ValueError(f"Geçersiz rol: {role}")
        with self._connect() as conn:
            conn.execute("INSERT INTO home_members (home_id, user_id, role, joined_at) "
                         "VALUES (?, ?, ?, CURRENT_TIMESTAMP) "
                         "ON CONFLICT (home_id, user_id) DO UPDATE SET role = excluded.role",
                         (home_id, user_id, role))

    def remove_member(self, home_id: int, user_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM home_members WHERE home_id = ? AND user_id = ?", (home_id, user_id))

    def homes_of_user(self, user_id: int) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT h.id, h.name, h.invite_code, m.role FROM homes h "
                "JOIN home_members m ON m.home_id = h.id WHERE m.user_id = ? ORDER BY h.id",
                (user_id,)).fetchall()
        return [dict(r) for r in rows]

    def members_of_home(self, home_id: int) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT u.id, u.username, m.role, m.joined_at FROM users u "
                "JOIN home_members m ON m.user_id = u.id WHERE m.home_id = ? "
                "ORDER BY m.role DESC, u.username",
                (home_id,)).fetchall()
        return [dict(r) for r in rows]

    # --- Ev ayarları (ev halkı ortak kullanır) ------------------------------
    def get_settings(self, home_id: int) -> dict[str, float]:
        with self._connect() as conn:
            rows = conn.execute("SELECT key, value FROM home_settings WHERE home_id = ?", (home_id,)).fetchall()
        return {r["key"]: r["value"] for r in rows}

    def set_setting(self, home_id: int, key: str, value: float) -> None:
        with self._connect() as conn:
            conn.execute("INSERT OR REPLACE INTO home_settings (home_id, key, value) VALUES (?, ?, ?)",
                         (home_id, key, float(value)))

    # --- Odalar ----------------------------------------------------------
    def list_rooms(self, home_id: int) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute("SELECT name FROM rooms WHERE home_id = ? ORDER BY id",
                                (home_id,)).fetchall()
        return [r["name"] for r in rows]

    def add_room(self, home_id: int, name: str) -> None:
        if not str(name).strip():
            raise ValueError("Oda adı boş olamaz.")
        with self._connect() as conn:
            conn.execute("INSERT OR IGNORE INTO rooms (home_id, name) VALUES (?, ?)",
                         (home_id, name.strip()))

    # --- Cihazlar --------------------------------------------------------
    def load_house(self, home_id: int) -> House:
        """Evin cihazlarını, eklenme sırasıyla House olarak yükler."""
        self.get_home(home_id)  # ev yoksa KeyError
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT d.name, d.power_w, d.hours_per_day, d.days_per_week, r.name AS room "
                "FROM devices d JOIN rooms r ON r.id = d.room_id "
                "WHERE d.home_id = ? ORDER BY d.position",
                (home_id,)).fetchall()
        return House([Device(r["name"], r["power_w"], r["hours_per_day"],
                             room=r["room"], days_per_week=r["days_per_week"]) for r in rows])

    def save_house(self, home_id: int, house: House) -> None:
        """Evin cihazlarını verilen House ile değiştirir (tek işlemde).

        Cihazların odaları yoksa oluşturulur. Bir hata olursa hiçbir şey değişmez.
        """
        self.get_home(home_id)
        with self._connect() as conn:
            conn.execute("DELETE FROM devices WHERE home_id = ?", (home_id,))
            for position, d in enumerate(house.devices):
                room = d.room or DEFAULT_ROOM
                conn.execute("INSERT OR IGNORE INTO rooms (home_id, name) VALUES (?, ?)",
                             (home_id, room))
                room_id = conn.execute("SELECT id FROM rooms WHERE home_id = ? AND name = ?",
                                       (home_id, room)).fetchone()["id"]
                conn.execute(
                    "INSERT INTO devices (home_id, room_id, position, name, power_w, "
                    "hours_per_day, days_per_week) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (home_id, room_id, position, d.name, d.power_w, d.hours_per_day,
                     d.days_per_week))
