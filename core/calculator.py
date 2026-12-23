"""Tüketim / maliyet hesapları."""

from core.models import Device, House

DAYS_PER_MONTH = 30
DEFAULT_UNIT_PRICE = 2.5  # TL/kWh (varsayılan; kullanıcı değiştirebilir)


DAYS_PER_WEEK = 7

# Dönem adı -> gün sayısı. Yıl 365 gün alınır (12 x 30 = 360 değil).
PERIODS = {"Günlük": 1, "Haftalık": 7, "Aylık": DAYS_PER_MONTH, "Yıllık": 365}


def daily_kwh(device: Device) -> float:
    """Ortalama günlük tüketim (kWh) = Güç (W) x Günlük kullanım (saat) / 1000 x (Haftalık gün / 7)

    Her gün kullanılan cihazlarda (days_per_week = 7) son çarpan 1'dir.
    """
    return device.power_w * device.hours_per_day / 1000 * device.days_per_week / DAYS_PER_WEEK


def monthly_kwh(device: Device) -> float:
    """Aylık tüketim (kWh) = Günlük tüketim x 30"""
    return daily_kwh(device) * DAYS_PER_MONTH


def monthly_cost(device: Device, unit_price: float = DEFAULT_UNIT_PRICE) -> float:
    """Aylık maliyet (TL) = Aylık tüketim x Birim fiyat (TL/kWh)"""
    _check_price(unit_price)
    return monthly_kwh(device) * unit_price


def period_kwh(device: Device, days: float = DAYS_PER_MONTH) -> float:
    """Verilen gün sayısındaki tüketim (kWh) = Günlük tüketim x gün"""
    return daily_kwh(device) * days


def house_period_kwh(house: House, days: float = DAYS_PER_MONTH) -> float:
    return sum(period_kwh(d, days) for d in house.devices)


def house_period_cost(house: House, unit_price: float = DEFAULT_UNIT_PRICE, days: float = DAYS_PER_MONTH) -> float:
    _check_price(unit_price)
    return house_period_kwh(house, days) * unit_price


def house_daily_kwh(house: House) -> float:
    return sum(daily_kwh(d) for d in house.devices)


def house_monthly_kwh(house: House) -> float:
    return sum(monthly_kwh(d) for d in house.devices)


def house_monthly_cost(house: House, unit_price: float = DEFAULT_UNIT_PRICE) -> float:
    _check_price(unit_price)
    return house_monthly_kwh(house) * unit_price


def per_person(total: float, people: int) -> float:
    """Evin toplamının (kWh veya TL) kişi başına düşen kısmı."""
    if people < 1:
        raise ValueError("Kişi sayısı en az 1 olmalı.")
    return total / people


def device_breakdown(house: House, unit_price: float = DEFAULT_UNIT_PRICE,
                     days: float = DAYS_PER_MONTH) -> list[dict]:
    """Cihaz bazlı tüketim, maliyet ve toplam içindeki pay (%); en çok tüketenden başlar.

    "monthly_kwh" / "monthly_cost" her zaman aylıktır; "kwh" / "cost" verilen gün sayısı içindir.
    Pay dönemden bağımsızdır.
    """
    _check_price(unit_price)
    total = house_monthly_kwh(house)
    rows = [
        {
            "name": d.name,
            "room": d.room,
            "monthly_kwh": monthly_kwh(d),
            "monthly_cost": monthly_kwh(d) * unit_price,
            "kwh": period_kwh(d, days),
            "cost": period_kwh(d, days) * unit_price,
            "share_percent": monthly_kwh(d) / total * 100 if total else 0.0,
        }
        for d in house.devices
    ]
    return sorted(rows, key=lambda r: r["monthly_kwh"], reverse=True)


def room_breakdown(house: House, unit_price: float = DEFAULT_UNIT_PRICE,
                   days: float = DAYS_PER_MONTH) -> list[dict]:
    """Oda bazlı tüketim (kWh), maliyet (TL), toplamdaki pay (%) ve cihazlar; en çok tüketen oda başta.

    Cihazı olmayan odalar listede yer almaz. Her odanın cihazları da çoktan aza sıralıdır.
    """
    rooms: dict[str, dict] = {}
    for r in device_breakdown(house, unit_price, days):  # zaten çoktan aza sıralı
        room = rooms.setdefault(r["room"], {"room": r["room"], "kwh": 0.0, "cost": 0.0,
                                            "share_percent": 0.0, "devices": []})
        room["kwh"] += r["kwh"]
        room["cost"] += r["cost"]
        room["share_percent"] += r["share_percent"]
        room["devices"].append(r["name"])
    return sorted(rooms.values(), key=lambda x: x["kwh"], reverse=True)


def _check_price(unit_price: float) -> None:
    if unit_price < 0:
        raise ValueError("Birim fiyat negatif olamaz.")


def room_lights(house: House, active: House, unit_price: float = DEFAULT_UNIT_PRICE,
                days: float = DAYS_PER_MONTH) -> list[dict]:
    """Ev görünümü için odalar: evdeki ekleniş sırasıyla, kapalı cihazlar dahil.

    active, house'un yalnızca açık cihazlarını içerir. light: odanın en çok tüketen
    odaya oranı (0-1); hiç açık cihazı olmayan odada 0'dır. devices: [(ad, açık mı)].
    """
    used = {r["room"]: r for r in room_breakdown(active, unit_price, days)}
    biggest = max((r["kwh"] for r in used.values()), default=0)
    on = {d.name for d in active.devices}
    rooms: dict[str, dict] = {}
    for device in house.devices:
        row = used.get(device.room, {})
        room = rooms.setdefault(device.room, {
            "room": device.room, "kwh": row.get("kwh", 0.0), "cost": row.get("cost", 0.0),
            "share_percent": row.get("share_percent", 0.0),
            "light": row.get("kwh", 0.0) / biggest if biggest else 0.0, "devices": []})
        room["devices"].append((device.name, device.name in on))
    return list(rooms.values())
