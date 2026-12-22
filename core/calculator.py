"""Tüketim / maliyet hesapları."""

from core.models import Device, House

DAYS_PER_MONTH = 30
DEFAULT_UNIT_PRICE = 2.5  # TL/kWh (varsayılan; kullanıcı değiştirebilir)


DAYS_PER_WEEK = 7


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


def house_daily_kwh(house: House) -> float:
    return sum(daily_kwh(d) for d in house.devices)


def house_monthly_kwh(house: House) -> float:
    return sum(monthly_kwh(d) for d in house.devices)


def house_monthly_cost(house: House, unit_price: float = DEFAULT_UNIT_PRICE) -> float:
    _check_price(unit_price)
    return house_monthly_kwh(house) * unit_price


def device_breakdown(house: House, unit_price: float = DEFAULT_UNIT_PRICE) -> list[dict]:
    """Cihaz bazlı aylık kWh, maliyet ve toplam içindeki pay (%); en çok tüketenden başlar."""
    _check_price(unit_price)
    total = house_monthly_kwh(house)
    rows = [
        {
            "name": d.name,
            "monthly_kwh": monthly_kwh(d),
            "monthly_cost": monthly_kwh(d) * unit_price,
            "share_percent": monthly_kwh(d) / total * 100 if total else 0.0,
        }
        for d in house.devices
    ]
    return sorted(rows, key=lambda r: r["monthly_kwh"], reverse=True)


def _check_price(unit_price: float) -> None:
    if unit_price < 0:
        raise ValueError("Birim fiyat negatif olamaz.")
