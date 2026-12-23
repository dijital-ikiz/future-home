"""Plotly grafikleri (Issue #7).

Bu dosya hesap yapmaz: sayılar core/ içindeki fonksiyonlardan gelir,
burada yalnızca grafiğe dönüştürülür.
"""

from __future__ import annotations

import plotly.graph_objects as go

from core.calculator import DAYS_PER_MONTH, DEFAULT_UNIT_PRICE, device_breakdown, monthly_kwh, room_breakdown
from core.models import House

CURRENT_COLOR = "#c3c9d6"   # mevcut durum: nötr gri
SCENARIO_COLOR = "#0f172a"  # senaryo / tüketim: koyu lacivert
TOP_COLOR = "#ffc933"       # en çok tüketen cihaz (ui.py'deki amber ile aynı)
RED = "#b4382c"             # artış / uyarı
INK = "#0f172a"
MUTED = "#5b6578"
GRID = "#eceff5"


def style(fig: go.Figure) -> go.Figure:
    """Tüm grafiklere ortak yazı tipi, ızgara ve şeffaf zemin uygular."""
    fig.update_layout(
        font=dict(family="Mulish, sans-serif", size=13, color=INK),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor="#ffffff", font_size=13, bordercolor=GRID),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, title_font=dict(size=12, color=MUTED),
                     tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, title_font=dict(size=12, color=MUTED),
                     tickfont=dict(color=INK))
    return fig


def breakdown_chart(house: House, unit_price: float = DEFAULT_UNIT_PRICE,
                    days: float = DAYS_PER_MONTH, unit: str = "ay") -> go.Figure:
    """Cihaz bazlı tüketim dağılımı (yatay çubuk, en çok tüketen en üstte).

    days: dönemin gün sayısı; unit: eksende yazacak dönem ("gün", "hafta", "ay", "yıl").
    """
    return _bars([(r["name"], r["kwh"], r["cost"], r["share_percent"])
                  for r in device_breakdown(house, unit_price, days)], unit)


def room_chart(house: House, unit_price: float = DEFAULT_UNIT_PRICE,
               days: float = DAYS_PER_MONTH, unit: str = "ay") -> go.Figure:
    """Oda bazlı tüketim dağılımı (Issue #28)."""
    return _bars([(r["room"], r["kwh"], r["cost"], r["share_percent"])
                  for r in room_breakdown(house, unit_price, days)], unit)


def _bars(rows, unit):
    """rows: [(ad, kWh, TL, pay %)] çoktan aza. Yatay çubuk grafiği çizer."""
    rows = list(reversed(rows))  # Plotly yatay çubukları alttan üste dizer; en büyüğü üste almak için ters çevir
    fig = go.Figure(go.Bar(
        x=[r[1] for r in rows],
        y=[r[0] for r in rows],
        orientation="h",
        marker_color=[TOP_COLOR if i == len(rows) - 1 else SCENARIO_COLOR for i in range(len(rows))],
        text=[f"%{r[3]:.0f}" for r in rows],
        textposition="outside", cliponaxis=False, textfont=dict(color=MUTED),
        customdata=[[r[2], r[3]] for r in rows],
        hovertemplate=(
            f"<b>%{{y}}</b><br>%{{x:.1f}} kWh/{unit}<br>%{{customdata[0]:.2f}} TL/{unit}"
            "<br>Toplamdaki pay: %{customdata[1]:.1f} (%)<extra></extra>"
        ),
    ))
    fig.update_layout(
        xaxis_title=f"Tüketim (kWh / {unit})",
        height=max(250, 35 * len(rows) + 80),
        margin=dict(t=10, l=10, r=70, b=40),
        showlegend=False,
        yaxis=dict(showgrid=False, automargin=True),
        xaxis=dict(tickangle=0, nticks=6),
    )
    return style(fig)


def scenario_device_chart(current: House, new: House) -> go.Figure:
    """Cihaz bazlı mevcut ve senaryo tüketimi (aylık kWh), yan yana çubuklar.

    Senaryo motoru cihazların sırasını korur; bu yüzden iki evin cihazları
    sırayla eşleştirilir. Cihaz değiştirildiyse etikette "eski → yeni" yazar.
    """
    pairs = []
    for old, changed in zip(current.devices, new.devices):
        label = old.name if old.name == changed.name else f"{old.name} → {changed.name}"
        pairs.append((label, monthly_kwh(old), monthly_kwh(changed)))
    pairs.sort(key=lambda p: p[1])  # en çok tüketen en üstte görünsün

    labels = [p[0] for p in pairs]
    hover = "<b>%{y}</b><br>%{fullData.name}: %{x:.1f} kWh/ay<extra></extra>"
    # Yatay gruplu çubukta ilk eklenen çubuk alta çizilir. "Mevcut" üstte
    # görünsün diye önce "Senaryo" eklenir, lejant sırası da ters çevrilir.
    fig = go.Figure([
        go.Bar(name="Senaryo", y=labels, x=[p[2] for p in pairs], orientation="h",
               marker_color=SCENARIO_COLOR, hovertemplate=hover),
        go.Bar(name="Mevcut", y=labels, x=[p[1] for p in pairs], orientation="h",
               marker_color=CURRENT_COLOR, hovertemplate=hover),
    ])
    fig.update_layout(
        barmode="group",
        bargap=0.3,
        xaxis_title="Aylık tüketim (kWh)",
        height=max(300, 45 * len(labels) + 100),
        margin=dict(t=30, l=10, r=10, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, traceorder="reversed"),
    )
    return style(fig)