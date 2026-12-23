"""Önerilen senaryolar (Issue #9).

Evdeki cihazlar için tasarruf seçeneklerini üretir ve hesaplar:
- verimsiz bir cihazı kütüphanedeki verimli karşılığıyla değiştirmek
  (ör. akkor ampul -> LED ampul),
- cihazı günde 1 saat daha az kullanmak.

Tüm sayılar burada, core/ katmanında hesaplanır. Yapay zekâ bu önerileri
yalnızca yorumlayabilir; kendisi hesap yapmaz.
"""
from __future__ import annotations

from dataclasses import dataclass

from core.calculator import DEFAULT_UNIT_PRICE
from core.models import Device, House
from core.scenarios import Comparison, change_hours, compare, replace_device

# Verimsiz cihaz -> kütüphanedeki verimli karşılığı
ALTERNATIVES = {
    "Akkor ampul": "LED ampul",
    "Floresan (tasarruflu) ampul": "LED ampul",
    "Klima (inverter olmayan)": "Klima (inverter)",
    "Buzdolabı (eski)": "Buzdolabı (A+++)",
}

# Kullanım süresi kısaltılması anlamsız olan, sürekli çalışan cihazlar
ALWAYS_ON_WORDS = ("buzdolab", "modem")

HOURS_STEP = 1.0  # süre önerisinde kaç saat azaltılacağı
MIN_HOURS = 2.0   # bundan az kullanılan cihazlara süre önerisi yapılmaz


@dataclass
class Suggestion:
    """Tek bir öneri: ne yapılacağı ve hesaplanmış etkisi."""

    device_name: str
    title: str
    comparison: Comparison
    new_device: Device | None = None  # cihaz değişimi ise yeni cihaz
    new_hours: float | None = None    # süre değişimi ise yeni süre


def apply_suggestion(house: House, suggestion: Suggestion) -> House:
    """Öneriyi eve uygular ve yeni evi döndürür (verilen ev değişmez)."""
    if suggestion.new_device is not None:
        return replace_device(house, suggestion.device_name, suggestion.new_device, keep_hours=True)
    return change_hours(house, suggestion.device_name, new_hours=suggestion.new_hours)


def _candidates(house: House, library: dict) -> list[Suggestion]:
    """Her cihaz için olası öneriler (henüz hesaplanmamış)."""
    found = []
    for device in house.devices:
        alt_name = ALTERNATIVES.get(device.name)
        if alt_name in library:
            item = library[alt_name]
            new_device = Device(alt_name, float(item["power_w"]), float(item["hours_per_day"]))
            found.append(Suggestion(device.name, f"{device.name} yerine {alt_name}",
                                    None, new_device=new_device))
        always_on = any(word in device.name.lower() for word in ALWAYS_ON_WORDS)
        if not always_on and device.hours_per_day >= MIN_HOURS:
            new_hours = device.hours_per_day - HOURS_STEP
            found.append(Suggestion(device.name, f"{device.name}: günde {HOURS_STEP:g} saat az kullan",
                                    None, new_hours=new_hours))
    return found


def all_suggestions(house: House, library: dict, unit_price: float = DEFAULT_UNIT_PRICE,
                    taken_names: set[str] = frozenset()) -> list[Suggestion]:
    """Tasarruf sağlayan bütün önerileri büyükten küçüğe döndürür.

    Bir cihazın hem yenileme hem süre önerisi olabilir. taken_names: evde bulunup `house`a
    dahil edilmemiş (kapalı) cihazların adları; aynı ada geçiren öneri elenir.
    """
    found = []
    for suggestion in _candidates(house, library):
        if suggestion.new_device is not None and suggestion.new_device.name in taken_names:
            continue
        try:
            new_house = apply_suggestion(house, suggestion)
        except ValueError:  # ör. evde aynı adlı bir cihaz zaten var
            continue
        suggestion.comparison = compare(house, new_house, unit_price)
        if suggestion.comparison.kwh_diff < -0.05:  # tasarruf yoksa önerme
            found.append(suggestion)
    return sorted(found, key=lambda s: s.comparison.kwh_diff)


def suggest_scenarios(house: House, library: dict, unit_price: float = DEFAULT_UNIT_PRICE,
                      limit: int = 3) -> list[Suggestion]:
    """En çok tasarruf sağlayan önerileri büyükten küçüğe döndürür.

    Her cihaz için yalnızca en iyi öneri tutulur; böylece liste çeşitli olur.
    `library`, kütüphanedeki cihazları {ad: {"power_w", "hours_per_day"}} olarak verir.
    """
    best = {}
    for suggestion in all_suggestions(house, library, unit_price):
        best.setdefault(suggestion.device_name, suggestion)  # liste sıralı: ilk gelen en iyisi
    return list(best.values())[:limit]
