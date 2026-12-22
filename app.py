"""Future Home — Streamlit arayüzü.

Çalıştırmak için: streamlit run app.py
"""

import json
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from ai.advisor import (
    AdvisorError,
    build_scenario_prompt,
    build_summary_prompt,
    explain_house,
    explain_scenario,
)
from core.calculator import (
    DEFAULT_UNIT_PRICE,
    daily_kwh,
    device_breakdown,
    house_daily_kwh,
    house_monthly_cost,
    house_monthly_kwh,
)
from core.models import Device, House
from core.scenarios import change_hours, compare, replace_device

LIBRARY_PATH = Path(__file__).parent / "data" / "devices.json"

st.set_page_config(page_title="Future Home", page_icon="🏠", layout="wide")


# --- Yardımcılar ----------------------------------------------------------
@st.cache_data
def load_library():
    """data/devices.json'daki hazır cihazları {ad: cihaz bilgisi} olarak döndürür."""
    data = json.loads(LIBRARY_PATH.read_text(encoding="utf-8"))
    return {d["name"]: d for d in data["devices"]}


def get_house():
    """Ev, sayfa yenilense de kaybolmasın diye session_state'te tutulur."""
    if "house" not in st.session_state:
        st.session_state.house = House()
    return st.session_state.house


def try_add(house, name, power_w, hours_per_day):
    try:
        house.add_device(Device(name.strip(), power_w, hours_per_day))
        st.session_state.message = ("success", f"'{name.strip()}' eklendi.")
    except ValueError as e:
        st.session_state.message = ("error", str(e))


def ai_comment(label, key, signature, ask):
    """Butona basılınca yapay zekâ yorumu alır; girdiler değişince eski yorum gösterilmez."""
    if st.button(label, key=key):
        try:
            with st.spinner("Yapay zekâ yorumluyor..."):
                st.session_state[f"{key}_result"] = (signature, ask())
        except AdvisorError as e:
            st.session_state.pop(f"{key}_result", None)
            st.error(str(e))
    saved = st.session_state.get(f"{key}_result")
    if saved and saved[0] == signature:
        st.markdown(saved[1])


house = get_house()
library = load_library()

st.title("🏠 Future Home")
st.caption("Yapay zekâ destekli ev dijital ikizi")

# --- Kenar çubuğu: birim fiyat --------------------------------------------
with st.sidebar:
    st.header("Ayarlar")
    unit_price = st.number_input(
        "Elektrik birim fiyatı (TL/kWh)",
        min_value=0.0,
        value=DEFAULT_UNIT_PRICE,
        step=0.1,
        help="Faturanızdaki kWh başına fiyatı girin.",
    )

# --- Bir önceki işlemin mesajı --------------------------------------------
if "message" in st.session_state:
    kind, text = st.session_state.pop("message")
    (st.success if kind == "success" else st.error)(text)

# --- 1. Cihaz ekleme ------------------------------------------------------
st.header("1. Cihaz ekle")
tab_library, tab_manual = st.tabs(["📚 Kütüphaneden seç", "✏️ Elle ekle"])

with tab_library:
    choice = st.selectbox("Cihaz", list(library))
    item = library[choice]
    col1, col2, col3 = st.columns(3)
    # key içinde seçilen cihaz olduğu için, cihaz değişince alanlar o cihazın
    # kütüphane değerleriyle yeniden dolar.
    name = col1.text_input(
        "Evdeki adı", value=choice, key=f"lib_name_{choice}",
        help="Aynı cihazdan iki tane varsa farklı ad verin (ör. 'Salon kliması').",
    )
    power = col2.number_input(
        "Güç (W)", min_value=0.0, value=float(item["power_w"]), step=10.0,
        key=f"lib_power_{choice}",
    )
    hours = col3.number_input(
        "Günlük kullanım (saat)", min_value=0.0, max_value=24.0,
        value=float(item["hours_per_day"]), step=0.5, key=f"lib_hours_{choice}",
    )
    if st.button("Eve ekle", key="add_library"):
        try_add(house, name, power, hours)
        st.rerun()

with tab_manual:
    with st.form("manual_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        name = col1.text_input("Cihaz adı")
        power = col2.number_input("Güç (W)", min_value=0.0, value=100.0, step=10.0)
        hours = col3.number_input(
            "Günlük kullanım (saat)", min_value=0.0, max_value=24.0, value=1.0, step=0.5
        )
        if st.form_submit_button("Eve ekle"):
            try_add(house, name, power, hours)
            st.rerun()

# --- 2. Evdeki cihazlar ve özet -------------------------------------------
st.header("2. Evimdeki cihazlar")

if not house.devices:
    st.info("Henüz cihaz eklemediniz. Yukarıdan kütüphaneden seçerek ya da elle ekleyin.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Günlük tüketim", f"{house_daily_kwh(house):.2f} kWh")
col2.metric("Aylık tüketim", f"{house_monthly_kwh(house):.1f} kWh")
col3.metric("Aylık maliyet", f"{house_monthly_cost(house, unit_price):.2f} TL")

devices_by_name = {d.name: d for d in house.devices}
rows = [
    {
        "Cihaz": r["name"],
        "Güç (W)": devices_by_name[r["name"]].power_w,
        "Saat/gün": devices_by_name[r["name"]].hours_per_day,
        "Günlük (kWh)": round(daily_kwh(devices_by_name[r["name"]]), 2),
        "Aylık (kWh)": round(r["monthly_kwh"], 1),
        "Aylık (TL)": round(r["monthly_cost"], 2),
        "Pay (%)": round(r["share_percent"], 1),
    }
    for r in device_breakdown(house, unit_price)
]
st.dataframe(rows, hide_index=True)
ai_comment(
    "🤖 Tüketimimi yorumla", "ai_house", build_summary_prompt(house, unit_price),
    lambda: explain_house(house, unit_price),
)

# --- 3. Cihaz düzenle / sil -----------------------------------------------
with st.expander("✏️ Cihazı düzenle veya sil"):
    selected = st.selectbox("Cihaz", list(devices_by_name), key="edit_choice")
    device = devices_by_name[selected]
    col1, col2 = st.columns(2)
    new_power = col1.number_input(
        "Güç (W)", min_value=0.0, value=float(device.power_w), step=10.0,
        key=f"edit_power_{selected}",
    )
    new_hours = col2.number_input(
        "Günlük kullanım (saat)", min_value=0.0, max_value=24.0,
        value=float(device.hours_per_day), step=0.5, key=f"edit_hours_{selected}",
    )
    col1, col2 = st.columns(2)
    if col1.button("Kaydet", key="save_edit"):
        house.update_device(selected, power_w=new_power, hours_per_day=new_hours)
        # Alanların yeni değerlerle dolması için eski girişleri temizle
        st.session_state.pop(f"edit_power_{selected}", None)
        st.session_state.pop(f"edit_hours_{selected}", None)
        st.session_state.message = ("success", f"'{selected}' güncellendi.")
        st.rerun()
    if col2.button("Sil", key="delete"):
        house.remove_device(selected)
        st.session_state.message = ("success", f"'{selected}' silindi.")
        st.rerun()

# --- 4. Senaryolar --------------------------------------------------------
st.header("3. Senaryo: Şunu değiştirirsem ne olur?")


def show_comparison(result, key):
    """Mevcut / yeni durum metrikleri ve karşılaştırma grafiği."""
    col1, col2, col3 = st.columns(3)
    col1.metric("Aylık tüketim", f"{result.new_kwh:.1f} kWh", f"{result.kwh_diff:+.1f} kWh",
                delta_color="inverse")
    col2.metric("Aylık maliyet", f"{result.new_cost:.2f} TL", f"{result.cost_diff:+.2f} TL",
                delta_color="inverse")
    col3.metric("Değişim", f"%{result.percent_change:+.1f}")
    fig = go.Figure(go.Bar(
        x=["Mevcut", "Yeni"], y=[result.current_cost, result.new_cost],
        text=[f"{result.current_kwh:.1f} kWh", f"{result.new_kwh:.1f} kWh"],
        marker_color=["#888888", "#2e8b57" if result.cost_diff <= 0 else "#c0392b"],
    ))
    fig.update_layout(yaxis_title="Aylık maliyet (TL)", height=320, margin=dict(t=20))
    st.plotly_chart(fig, width="stretch", key=key)


tab_hours, tab_replace = st.tabs(["⏱️ Kullanım süresini değiştir", "🔄 Cihazı değiştir"])

with tab_hours:
    target = st.selectbox("Cihaz", list(devices_by_name), key="sc_hours_device")
    current_hours = devices_by_name[target].hours_per_day
    new_hours_value = st.slider(
        f"Yeni günlük kullanım (saat) — şu an {current_hours:g}", 0.0, 24.0,
        float(current_hours), 0.5, key=f"sc_hours_{target}",
    )
    result = compare(house, change_hours(house, target, new_hours=new_hours_value), unit_price)
    show_comparison(result, key="chart_hours")
    description = f"{target}: günlük kullanım {current_hours:g} saatten {new_hours_value:g} saate"
    ai_comment(
        "🤖 Senaryoyu yorumla", "ai_hours", build_scenario_prompt(description, result),
        lambda: explain_scenario(description, result),
    )

with tab_replace:
    old_name = st.selectbox("Değiştirilecek cihaz", list(devices_by_name), key="sc_rep_old")
    new_choice = st.selectbox("Yeni cihaz (kütüphaneden)", list(library), key="sc_rep_new")
    keep = st.checkbox("Eski cihazın kullanım süresini koru", value=True, key="sc_rep_keep")
    lib_item = library[new_choice]
    try:
        replacement = Device(new_choice, float(lib_item["power_w"]), float(lib_item["hours_per_day"]))
        new_house = replace_device(house, old_name, replacement, keep_hours=keep)
        result = compare(house, new_house, unit_price)
        show_comparison(result, key="chart_replace")
        description = f"{old_name} yerine {new_choice}"
        ai_comment(
            "🤖 Senaryoyu yorumla", "ai_replace", build_scenario_prompt(description, result),
            lambda: explain_scenario(description, result),
        )
    except ValueError as e:
        st.error(str(e))
