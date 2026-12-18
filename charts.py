"""Plotly grafikleri (Issue #7).

Bu dosya hesap yapmaz: sayılar core/ içindeki fonksiyonlardan gelir,
burada yalnızca grafiğe dönüştürülür.
"""

from __future__ import annotations

import plotly.graph_objects as go

from core.calculator import DEFAULT_UNIT_PRICE, device_breakdown, monthly_kwh
from core.models import House

CURRENT_COLOR = "#9c9c9c"   # mevcut durum: nötr gri
SCENARIO_COLOR = "#257de0"  # senaryo / tüketim: mavi


def breakdown_chart(house: House, unit_price: float = DEFAULT_UNIT_PRICE) -> go.Figure:
    """Cihaz bazlı aylık tüketim dağılımı (yatay çubuk, en çok tüketen en üstte)."""
    rows = device_breakdown(house, unit_price)
    rows.reverse()  # Plotly yatay çubukları alttan üste dizer; en büyüğü üste almak için ters çevir
    fig = go.Figure(go.Bar(
        x=[r["monthly_kwh"] for r in rows],
        y=[r["name"] for r in rows],
        orientation="h",
        marker_color=SCENARIO_COLOR,
        text=[f"%{r['share_percent']:.0f}" for r in rows],
        textposition="outside",
        customdata=[[r["monthly_cost"], r["share_percent"]] for r in rows],
        hovertemplate=(
            "<b>%{y}</b><br>%{x:.1f} kWh/ay<br>%{customdata[0]:.2f} TL/ay"
            "<br>Toplamdaki pay: %{customdata[1]:.1f} (%)<extra></extra>"
        ),
    ))
    fig.update_layout(
        xaxis_title="Aylık tüketim (kWh)",
        height=max(250, 35 * len(rows) + 80),
        margin=dict(t=10, l=10, r=50, b=40),
        showlegend=False,
    )
    return fig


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
    return fig