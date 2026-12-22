"""Senaryo motoru (Issue #6).

Mevcut evin (House) bir kopyası üzerinde "ya şunu değiştirirsem?" senaryoları uygular
ve mevcut / yeni durumu kıyaslar. Orijinal ev hiçbir zaman değiştirilmez.
"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass

from core.calculator import (
    DEFAULT_UNIT_PRICE, house_monthly_cost, house_monthly_kwh, monthly_kwh,
)
from core.models import Device, House


@dataclass
class Comparison:
    """Mevcut ve yeni durumun karşılaştırması (aylık)."""

    current_kwh: float
    new_kwh: float
    current_cost: float
    new_cost: float

    @property
    def kwh_diff(self) -> float:
        """Yeni - mevcut (negatif = tasarruf)."""
        return self.new_kwh - self.current_kwh

    @property
    def cost_diff(self) -> float:
        return self.new_cost - self.current_cost

    @property
    def percent_change(self) -> float:
        """Tüketimdeki yüzde değişim; mevcut tüketim 0 ise 0 döner."""
        if self.current_kwh == 0:
            return 0.0
        return self.kwh_diff / self.current_kwh * 100

    def to_dict(self) -> dict:
        return {
            "current_kwh": self.current_kwh,
            "new_kwh": self.new_kwh,
            "kwh_diff": self.kwh_diff,
            "current_cost": self.current_cost,
            "new_cost": self.new_cost,
            "cost_diff": self.cost_diff,
            "percent_change": self.percent_change,
        }


def change_hours(house: House, device_name: str, *, new_hours: float | None = None,
                 delta_hours: float | None = None) -> House:
    """Cihazın günlük kullanım süresini değiştirir (yeni ev döndürür).

    Ya `new_hours` (mutlak) ya da `delta_hours` (ör. klima -2 saat) verilir.
    Süre 0 altına düşerse 0'a, 24 üstüne çıkarsa 24'e sabitlenir.
    """
    if (new_hours is None) == (delta_hours is None):
        raise ValueError("new_hours veya delta_hours'tan tam olarak biri verilmeli.")
    new_house = deepcopy(house)
    current = new_house.get_device(device_name).hours_per_day
    target = new_hours if new_hours is not None else current + delta_hours
    new_house.update_device(device_name, hours_per_day=min(24, max(0, target)))
    return new_house


def replace_device(house: House, device_name: str, new_device: Device, *,
                   keep_hours: bool = True) -> House:
    """Bir cihazı başka bir cihazla değiştirir (ör. ampul -> LED); yeni ev döndürür.

    Yeni cihaz eskisinin odasına konur. keep_hours=True ise eski cihazın kullanım
    süresi (saat ve haftalık gün) yeni cihaza aktarılır.
    """
    new_house = deepcopy(house)
    old = new_house.get_device(device_name)
    replacement = deepcopy(new_device)
    replacement.room = old.room  # yeni cihaz eskisinin odasına konur
    if keep_hours:
        replacement.hours_per_day = old.hours_per_day
        replacement.days_per_week = old.days_per_week
    replacement.validate()
    if replacement.name != old.name and any(d.name == replacement.name for d in new_house.devices):
        raise ValueError(f"'{replacement.name}' adlı bir cihaz zaten var.")
    new_house.devices[new_house.devices.index(old)] = replacement
    return new_house


def compare(current: House, new: House, unit_price: float = DEFAULT_UNIT_PRICE) -> Comparison:
    """İki evin aylık kWh / TL farkını ve yüzde değişimini hesaplar."""
    return Comparison(
        current_kwh=house_monthly_kwh(current),
        new_kwh=house_monthly_kwh(new),
        current_cost=house_monthly_cost(current, unit_price),
        new_cost=house_monthly_cost(new, unit_price),
    )


def device_comparison(current: House, new: House, device_name: str,
                      new_device_name: str | None = None,
                      unit_price: float = DEFAULT_UNIT_PRICE) -> Comparison:
    """Tek bir cihazın etkisi (cihaz değiştirildiyse new_device_name verilir)."""
    old_kwh = monthly_kwh(current.get_device(device_name))
    new_kwh = monthly_kwh(new.get_device(new_device_name or device_name))
    return Comparison(old_kwh, new_kwh, old_kwh * unit_price, new_kwh * unit_price)
