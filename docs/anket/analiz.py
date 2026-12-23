"""Anket yanıtlarını raporun 5. bölümü için özetler (Issue #11).

Kullanım: python docs/anket/analiz.py yanitlar.csv
Dosya, Google Forms yanıt tablosunun CSV olarak indirilmiş halidir. Çıktı Markdown'dır.
"""
from __future__ import annotations

import csv
import io
import sys
from pathlib import Path

# Örnek evin doğru yanıtları; tests/test_anket.py bunları core/ hesaplarıyla karşılaştırır
ANSWERS = {
    "B1": "Klima",
    "B2": "700 TL",
    "B3": "180 TL",
    "B4": "Klimayı günde 1 saat az kullanmak",
    "B5": "20 yıldan uzun",
}
ATTITUDES = ["T1", "T2", "T3", "T4"]
APP_ITEMS = ["U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8", "U9"]
GROUPS = ["D1", "D2", "D3"]
OPEN = ["A1", "A2", "A3"]


def _code(title: str) -> str:
    """"Ö-B1) Bu evde..." başlığından Ö-B1 kodunu alır."""
    return title.split(")", 1)[0].strip()


def read_answers(text: str) -> tuple[list[dict], dict[str, str]]:
    """CSV'yi {kod: yanıt} satırlarına çevirir; ayrıca {kod: soru metni} döndürür."""
    text = text.lstrip("\ufeff")
    expected = [p + b for p in ("Ö-", "S-") for b in [*ANSWERS, *ATTITUDES]] + APP_ITEMS
    # Google virgül, Türkçe Excel noktalı virgül kullanır: soruları bulan ayırıcı seçilir
    tables = [list(csv.reader(io.StringIO(text), delimiter=d)) or [[]] for d in ",;"]
    header, *data = max(tables, key=lambda table: len(set(expected) & {_code(h) for h in table[0]}))
    codes = [_code(h) for h in header]
    titles = {c: h.split(")", 1)[1].strip() for c, h in zip(codes, header) if ")" in h}
    missing = [c for c in expected if c not in codes]
    if missing:
        raise ValueError("Dosyada şu sorular bulunamadı: " + ", ".join(missing))
    return [dict(zip(codes, (v.strip() for v in row))) for row in data if any(v.strip() for v in row)], titles


def paired_scores(rows: list[dict], items: list[str]) -> list[tuple[float, float]]:
    """Ölçek sorularının (önce, sonra) kişi ortalamaları; eksik yanıtı olan kişi alınmaz."""
    pairs = []
    for r in rows:
        before, after = [r["Ö-" + i] for i in items], [r["S-" + i] for i in items]
        if all(before) and all(after):
            pairs.append((mean(map(float, before)), mean(map(float, after))))
    return pairs


def knowledge(rows: list[dict]) -> list[tuple[int, int]]:
    """Her katılımcının (önce, sonra) doğru sayısı; "Bilmiyorum" yanlış sayılır."""
    return [tuple(sum(r[p + k] == v for k, v in ANSWERS.items()) for p in ("Ö-", "S-")) for r in rows]


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def tr(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def _direction(pairs) -> str:
    up, same, down = (sum(f(a, b) for a, b in pairs) for f in
                      (lambda a, b: b > a, lambda a, b: b == a, lambda a, b: b < a))
    return f"{up} kişide arttı, {same} kişide değişmedi, {down} kişide azaldı"


def report(rows: list[dict], titles: dict[str, str]) -> str:
    n = len(rows)
    if n == 0:
        raise ValueError("Dosyada yanıt yok.")
    out = [f"## Katılımcılar\n\nToplam {n} kişi.\n"]
    for g in GROUPS:
        values = [r[g] for r in rows if r.get(g)]
        counts = ", ".join(f"{v}: {values.count(v)}" for v in dict.fromkeys(sorted(values)))
        out.append(f"- {titles.get(g, g)}: {counts}")

    out.append("\n## Örnek ev soruları (doğru yanıt veren kişi sayısı)\n\n| Soru | Önce (tahmin) | Sonra (ekranlarla) |\n|---|---:|---:|")
    for k, answer in ANSWERS.items():
        before, after = (sum(r[p + k] == answer for r in rows) for p in ("Ö-", "S-"))
        out.append(f"| {titles['Ö-' + k]} | {before}/{n} | {after}/{n} |")
    pairs = knowledge(rows)
    out.append(f"| **Kişi başı ortalama doğru (5 soru)** | **{tr(mean(a for a, _ in pairs))}** | "
               f"**{tr(mean(b for _, b in pairs))}** |\n\nDoğru sayısı {_direction(pairs)}.")

    out.append("\n## Kendi değerlendirmeleri (1-5 ortalaması)\n\n| İfade | Önce | Sonra | Fark |\n|---|---:|---:|---:|")
    for t in ATTITUDES:
        pair = paired_scores(rows, [t])
        if pair:
            before, after = mean(a for a, _ in pair), mean(b for _, b in pair)
            out.append(f"| {titles['Ö-' + t]} | {tr(before)} | {tr(after)} | {'+' if after >= before else ''}{tr(after - before)} |")
    total = paired_scores(rows, ATTITUDES)
    if total:
        out.append(f"\nDört ifadenin ortalaması {_direction(total)}.")

    out.append("\n## Ekranlar hakkında (1-5)\n\n| İfade | Ortalama | 4 veya 5 veren |\n|---|---:|---:|")
    for u in APP_ITEMS:
        values = [float(r[u]) for r in rows if r[u]]
        if values:
            out.append(f"| {titles[u]} | {tr(mean(values))} | {sum(v >= 4 for v in values)}/{len(values)} |")

    out.append("\n## Açık uçlu yanıtlar")
    for a in OPEN:
        out.append(f"\n**{titles.get(a, a)}**\n")
        out += [f"- {' '.join(r[a].split())}" for r in rows if r.get(a)] or ["- Yanıt yok"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Kullanım: python docs/anket/analiz.py yanitlar.csv")
    try:
        print(report(*read_answers(Path(sys.argv[1]).read_text(encoding="utf-8"))))
    except (OSError, ValueError) as error:
        sys.exit(f"Hata: {error}")
