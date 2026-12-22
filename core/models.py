"""Cihaz ve Ev veri modelleri."""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_ROOM = "Diğer"

@dataclass
class Device:
    """Evdeki bir elektrikli cihaz."""

    name: str
    power_w: float              # güç, watt (W)
    hours_per_day: float        # kullanıldığı günlerde günlük kullanım, saat
    room: str = DEFAULT_ROOM    # bulunduğu oda
    days_per_week: float = 7    # haftada kaç gün kullanıldığı (ör. çamaşır makinesi 3)

    def __post_init__(self):
        self.validate()

    def validate(self):
        """Değerler geçersizse ValueError fırlatır."""
        if not str(self.name).strip():
            raise ValueError("Cihaz adı boş olamaz.")
        if self.power_w < 0:
            raise ValueError(f"{self.name}: güç negatif olamaz.")
        if not 0 <= self.hours_per_day <= 24:
            raise ValueError(f"{self.name}: günlük kullanım 0-24 saat arasında olmalı.")
        if not 0 <= self.days_per_week <= 7:
            raise ValueError(f"{self.name}: haftalık kullanım 0-7 gün arasında olmalı.")
        self.room = str(self.room).strip() or DEFAULT_ROOM


@dataclass
class House:
    """Evin dijital ikizi: cihaz listesi."""

    devices: list[Device] = field(default_factory=list)

    def get_device(self, name):
        """Ada göre cihazı bulur; yoksa KeyError fırlatır."""
        for device in self.devices:
            if device.name == name:
                return device
        raise KeyError(f"'{name}' adlı cihaz bulunamadı.")

    def add_device(self, device):
        if any(d.name == device.name for d in self.devices):
            raise ValueError(f"'{device.name}' adlı bir cihaz zaten var.")
        self.devices.append(device)

    def remove_device(self, name):
        self.devices.remove(self.get_device(name))

    def update_device(self, current_name, **changes):
        """Örnek: house.update_device("Klima", hours_per_day=2)"""
        device = self.get_device(current_name)
        new_name = changes.get("name", current_name)
        if new_name != current_name and any(d.name == new_name for d in self.devices):
            raise ValueError(f"'{new_name}' adlı bir cihaz zaten var.")

        updated = Device(**{**asdict(device), **changes})  # geçersizse burada hata verir
        index = self.devices.index(device)
        self.devices[index] = updated

    # --- JSON kaydet / yükle ---
    def save_json(self, path):
        data = asdict(self)
        Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load_json(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        devices = [Device(**d) for d in data.get("devices", [])]
        return cls(devices=devices)