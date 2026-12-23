"""Anketin cevap anahtarı ve analiz betiği (Issue #11)."""

import csv
import importlib.util
import io
import json
from pathlib import Path

import pytest

from core.advice import payback_months
from core.calculator import device_breakdown, house_monthly_cost
from core.models import Device, House
from core.scenarios import change_hours, compare, replace_device

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("analiz", ROOT / "docs" / "anket" / "analiz.py")
analiz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analiz)

LIBRARY = {d["name"]: d for d in json.loads((ROOT / "data" / "devices.json").read_text(encoding="utf-8"))["devices"]}
SAMPLE = ["Klima (inverter olmayan)", "Buzdolabı (eski)", "Akkor ampul", "Televizyon", "Çamaşır makinesi",
          "Elektrikli fırın", "Modem"]


def device(name):
    return Device(name, LIBRARY[name]["power_w"], LIBRARY[name]["hours_per_day"])


def test_answer_key_matches_calculations():
    house = House([device(n) for n in SAMPLE])
    klima = "Klima (inverter olmayan)"

    def saving(new):
        return -compare(house, new, 2.5).cost_diff

    assert device_breakdown(house, 2.5)[0]["name"] == klima  # B1
    assert house_monthly_cost(house, 2.5) == pytest.approx(708)  # B2: 700 TL
    assert saving(change_hours(house, klima, delta_hours=-2)) == pytest.approx(180)  # B3
    options = {  # B4
        "buzdolabı": saving(replace_device(house, "Buzdolabı (eski)", device("Buzdolabı (A+++)"))),
        "ampul": saving(replace_device(house, "Akkor ampul", device("LED ampul"))),
        "klima": saving(change_hours(house, klima, delta_hours=-1)),
        "televizyon": saving(change_hours(house, "Televizyon", delta_hours=-1)),
    }
    assert max(options, key=options.get) == "klima"
    inverter = saving(replace_device(house, klima, device("Klima (inverter)")))
    assert LIBRARY["Klima (inverter)"]["price_tl"] == 35000
    assert payback_months(35000, inverter) > 20 * 12  # B5


def test_form_contains_every_correct_answer():
    form = (ROOT / "docs" / "anket" / "form.gs").read_text(encoding="utf-8")
    for answer in analiz.ANSWERS.values():
        assert f"'{answer}'" in form


def csv_text(rows, delimiter=","):
    codes = ["D1", "D2", "D3"] + [p + c for p in ("Ö-", "S-") for c in [*analiz.ANSWERS, *analiz.ATTITUDES]]
    codes += analiz.APP_ITEMS + analiz.OPEN
    out = io.StringIO()
    writer = csv.writer(out, delimiter=delimiter)
    writer.writerow(["Zaman damgası"] + [f"{c}) Soru, {c}" for c in codes])
    for r in rows:
        writer.writerow(["x"] + [r.get(c, "") for c in codes])
    return out.getvalue()


def person(before_right, before, after):
    r = {"D1": "18-24", "D2": "Ben", "D3": "Hiç", "A1": "Senaryolar, çok\nfaydalı"}
    for i, (k, v) in enumerate(analiz.ANSWERS.items()):
        r["Ö-" + k] = v if i < before_right else "Bilmiyorum"
        r["S-" + k] = v
    r |= {"Ö-" + t: str(before) for t in analiz.ATTITUDES} | {"S-" + t: str(after) for t in analiz.ATTITUDES}
    return r | {u: "4" for u in analiz.APP_ITEMS}


@pytest.mark.parametrize("delimiter", [",", ";"])
def test_report_numbers(delimiter):
    rows, titles = analiz.read_answers("\ufeff" + csv_text([person(1, 2, 4), person(2, 3, 3)], delimiter))
    assert analiz.knowledge(rows) == [(1, 5), (2, 5)]
    assert analiz.paired_scores(rows, analiz.ATTITUDES) == [(2, 4), (3, 3)]
    text = analiz.report(rows, titles)
    assert "**1,5** | **5,0**" in text
    assert "| 2,5 | 3,5 | +1,0 |" in text
    assert "1 kişide arttı, 1 kişide değişmedi, 0 kişide azaldı" in text
    assert "- Senaryolar, çok faydalı" in text


def test_missing_question_and_empty_file_are_reported():
    with pytest.raises(ValueError, match="Ö-B1"):
        analiz.read_answers("Zaman,D1) Yaş\nx,18-24\n")
    with pytest.raises(ValueError, match="yanıt yok"):
        analiz.report(*analiz.read_answers(csv_text([])))
