"""Akıllı öneriler (Issue #29).

Geri ödeme süresi, üç zamanlı tarife, bekleme tüketimi ve bütçe hedefi burada hesaplanır.
Yapay zekâ bu sonuçları yalnızca açıklar; kendisi hesap yapmaz.

Ekrandaki fatura tek (ortalama) birim fiyatla hesaplanır ve bekleme tüketimini içermez.
Bu yüzden bütçe planı yalnızca faturayı doğrudan değiştiren önerileri kullanır: cihaz yenileme
ve süre kısaltma. Gece tarifesi ile bekleme önerileri ek kazançtır, plana sayılmaz.
"""
from __future__ import annotations

from dataclasses import dataclass

from core.calculator import (
    DAYS_PER_MONTH, DEFAULT_UNIT_PRICE, PERIODS, house_monthly_cost, monthly_kwh,
)
from core.models import House
from core.scenarios import change_hours, replace_device
from core.suggestions import ALWAYS_ON_WORDS, HOURS_STEP, MIN_HOURS, Suggestion, all_suggestions

# Üç zamanlı tarifenin saatleri: (ad, başlangıç, bitiş)
ZONES = {"day": ("Gündüz", 6, 17), "peak": ("Puant", 17, 22), "night": ("Gece", 22, 6)}

# Çalışma saati kaydırılabilen cihazlar (saç kurutma makinesi kaydırılamaz)
SHIFTABLE_WORDS = ("çamaşır", "bulaşık", "kurutma")
NOT_SHIFTABLE_WORDS = ("saç",)

QUICK_PAYBACK_MONTHS = 24    # bundan kısa sürede kendini ödeyen cihaz bütçe planında öne alınır
LONG_PAYBACK_MONTHS = 120    # bundan uzunsa yalnızca tasarruf için yenilemeye değmez
MAX_CUT_RATIO = 0.5          # bütçe planı bir cihazın süresini en fazla yarıya indirir
_EPS = 0.005                 # yarım kuruşluk yuvarlama payı


def zone_of(hour: int) -> str:
    """Saatin düştüğü tarife dilimi: day / peak / night."""
    if not 0 <= hour <= 23:
        raise ValueError("Saat 0-23 arasında olmalı.")
    return "day" if 6 <= hour < 17 else "peak" if 17 <= hour < 22 else "night"


@dataclass
class Advice:
    """Birden çok cihazı kapsayan öneri (gece tarifesi, bekleme) ve aylık kazancı."""

    devices: list[str]
    kwh: float          # ilgili aylık tüketim
    monthly_saving: float  # TL


def shift_advice(house: House, prices: dict[str, float], current_zone: str) -> Advice | None:
    """Kaydırılabilir makineler gece çalıştırılırsa aylık kazanç; kazanç yoksa None.

    prices: {"day", "peak", "night"} birim fiyatları (TL/kWh). Tüketim değişmez, fiyat değişir.
    """
    if any(prices[z] < 0 for z in ZONES):
        raise ValueError("Birim fiyat negatif olamaz.")
    devices = [d for d in house.devices if _is_shiftable(d.name) and monthly_kwh(d) > 0]
    kwh = sum(monthly_kwh(d) for d in devices)
    saving = kwh * (prices[current_zone] - prices["night"])
    return Advice([d.name for d in devices], kwh, saving) if saving > _EPS else None


def _is_shiftable(name: str) -> bool:
    lowered = name.lower()
    return any(w in lowered for w in SHIFTABLE_WORDS) and not any(w in lowered for w in NOT_SHIFTABLE_WORDS)


def _library_item(name: str, library: dict) -> dict:
    """Cihazın kütüphanedeki karşılığı; "Televizyon 2" gibi adlar da eşleşir."""
    if name in library:
        return library[name]
    return next((item for lib, item in library.items() if lib.lower() in name.lower()), {})


def standby_advice(house: House, library: dict, unit_price: float = DEFAULT_UNIT_PRICE) -> Advice | None:
    """Kullanılmadığı saatlerde fişi çekilirse kazanç. Bekleme gücü (standby_w) kütüphaneden gelir."""
    if unit_price < 0:
        raise ValueError("Birim fiyat negatif olamaz.")
    names, kwh = [], 0.0
    for device in house.devices:
        watt = float(_library_item(device.name, library).get("standby_w", 0))
        idle_hours = 24 - device.hours_per_day * device.days_per_week / 7
        if watt > 0 and idle_hours > 0:
            names.append(device.name)
            kwh += watt * idle_hours / 1000 * DAYS_PER_MONTH
    return Advice(names, kwh, kwh * unit_price) if names else None


def payback_months(price: float, monthly_saving: float) -> float | None:
    """Cihaz fiyatının tasarrufla geri dönme süresi (ay); tasarruf yoksa None.

    Fiyat / yıllık tasarruf; yıl 365 gün, ay 30 gün alınır.
    """
    if price < 0:
        raise ValueError("Cihaz fiyatı negatif olamaz.")
    if monthly_saving <= 0:
        return None
    return price / (monthly_saving / DAYS_PER_MONTH * PERIODS["Yıllık"]) * 12


# --- Bütçe hedefi -----------------------------------------------------------
@dataclass
class BudgetStep:
    """Plandaki bir adım ve o adımdan sonraki aylık fatura."""

    title: str
    saving: float
    cost_after: float
    price: float | None = None  # cihaz yenileme ise fiyatı


@dataclass
class BudgetPlan:
    current_cost: float
    target: float
    steps: list[BudgetStep]
    new_house: House

    @property
    def final_cost(self) -> float:
        return self.steps[-1].cost_after if self.steps else self.current_cost

    @property
    def reached(self) -> bool:
        return self.final_cost <= self.target + _EPS

    @property
    def investment(self) -> float:
        return sum(s.price or 0 for s in self.steps)


def _build(house: House, cuts: dict[str, float], swaps: dict[str, Suggestion]) -> House:
    """Süre kısaltmalarını ve cihaz değişimlerini birlikte uygular (verilen ev değişmez)."""
    new = House(list(house.devices))
    for name, cut in cuts.items():
        if cut:
            new = change_hours(new, name, delta_hours=-cut)
    for name, swap in swaps.items():
        new = replace_device(new, name, swap.new_device, keep_hours=True)
    return new


def budget_plan(house: House, library: dict, target: float, unit_price: float = DEFAULT_UNIT_PRICE,
                prices: dict[str, float] | None = None, taken_names: set[str] = frozenset()) -> BudgetPlan:
    """Aylık faturayı hedefe indirmeye yetecek en az öneriyi seçer.

    Sıra: kendini 2 yıldan kısa sürede ödeyen cihazlar, sonra ücretsiz süre kısaltmaları,
    en son pahalı cihazlar. Hedefe ulaşınca durur ve gereksiz kalan adımları çıkarır.
    prices: {yeni cihaz adı: fiyat}.
    """
    if target < 0:
        raise ValueError("Bütçe hedefi negatif olamaz.")
    prices = prices or {}
    cuts: dict[str, float] = {}
    swaps: dict[str, Suggestion] = {}

    def cost(c=None, s=None):
        return house_monthly_cost(_build(house, cuts if c is None else c, swaps if s is None else s), unit_price)

    def met(value):
        return value <= target + _EPS

    replacements = [s for s in all_suggestions(house, library, unit_price, taken_names) if s.new_device]
    ranked = sorted(((payback_months(prices[s.new_device.name], -s.comparison.cost_diff)
                      if s.new_device.name in prices else None, s) for s in replacements),
                    key=lambda p: float("inf") if p[0] is None else p[0])

    def add_swaps(quick):
        for months, sug in ranked:
            if met(cost()):
                return
            is_quick = months is not None and months <= QUICK_PAYBACK_MONTHS
            # aynı yeni cihaz (ör. LED ampul) eve iki kez aynı adla eklenemez
            if is_quick == quick and all(s.new_device.name != sug.new_device.name for s in swaps.values()):
                swaps[sug.device_name] = sug

    def add_cuts():
        while not met(cost()):
            options = []
            for d in house.devices:
                cut = cuts.get(d.name, 0) + HOURS_STEP
                if (d.hours_per_day >= MIN_HOURS and cut <= d.hours_per_day * MAX_CUT_RATIO
                        and not any(w in d.name.lower() for w in ALWAYS_ON_WORDS)):
                    options.append((cost(c={**cuts, d.name: cut}), d.name, cut))
            best = min(options, default=None)
            if best is None or best[0] >= cost() - _EPS:
                return
            cuts[best[1]] = best[2]

    add_swaps(quick=True)
    add_cuts()
    add_swaps(quick=False)

    if met(cost()):  # sonradan gereksiz kalan adımları çıkar: önce pahalı cihazlar, sonra küçük kısaltmalar
        for name in sorted(swaps, key=lambda n: -prices.get(swaps[n].new_device.name, 0)):
            rest = {k: v for k, v in swaps.items() if k != name}
            if met(cost(s=rest)):
                swaps = rest
        for name in sorted(cuts, key=lambda n: cost(c={k: v for k, v in cuts.items() if k != n})):
            while cuts.get(name, 0) and met(cost(c={**cuts, name: cuts[name] - HOURS_STEP})):
                cuts[name] -= HOURS_STEP

    current = before = house_monthly_cost(house, unit_price)
    steps: list[BudgetStep] = []
    done_cuts: dict[str, float] = {}
    done_swaps: dict[str, Suggestion] = {}
    for name, swap in swaps.items():
        done_swaps[name] = swap
        after = cost(c={}, s=done_swaps)
        steps.append(BudgetStep(swap.title, before - after, after, prices.get(swap.new_device.name)))
        before = after
    for name, cut in cuts.items():
        if cut:
            done_cuts[name] = cut
            after = cost(c=done_cuts)
            steps.append(BudgetStep(f"{name}: günde {cut:g} saat az kullan", before - after, after))
            before = after
    return BudgetPlan(current, target, steps, _build(house, cuts, swaps))
