"""Future Home — Streamlit arayüzü.

Çalıştırmak için: streamlit run app.py
"""

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import plotly.graph_objects as go
import streamlit as st

from account import account_sidebar, household_page, profile_page, require_account
from ai.advisor import (
    AdvisorError,
    build_advice_prompt,
    build_scenario_prompt,
    build_summary_prompt,
    stream_advice,
    stream_house,
    stream_scenario,
)
from charts import CURRENT_COLOR, RED, style, breakdown_chart, room_chart, scenario_device_chart
from core.advice import (
    LONG_PAYBACK_MONTHS,
    QUICK_PAYBACK_MONTHS,
    ZONES,
    budget_plan,
    payback_months,
    shift_advice,
    standby_advice,
)
from core.calculator import (
    DEFAULT_UNIT_PRICE,
    PERIODS,
    device_breakdown,
    house_daily_kwh,
    house_monthly_kwh,
    house_period_cost,
    house_period_kwh,
    period_kwh,
    room_lights,
)
from core.models import Device, House
from core.carbon import CO2_KG_PER_KWH, co2_kg
from core.demo import ensure_demo
from core.storage import Storage
from core.report import monthly_csv
from core.scenarios import change_hours, compare, replace_device
from core.suggestions import all_suggestions, apply_suggestion
from ui import (
    CATS,
    CSS,
    DARK_CSS,
    PERIOD_WORDS,
    advice_html,
    brand_html,
    budget_html,
    carbon_html,
    co2_note,
    day_strip_html,
    default_room,
    fmt_money,
    fmt_num,
    fmt_price,
    greeting,
    house_scene_html,
    category_of,
    device_icon_key,
    gauge_html,
    qcard_html,
    empty_state_html,
    hero_html,
    preview_html,
    result_html,
    row_bar_html,
    row_name_html,
    payback_html,
    payback_text,
    saving_html,
    tip_html,
    val_html,
)

LIBRARY_PATH = Path(__file__).parent / "data" / "devices.json"
CHART_CONFIG = {"displayModeBar": False}  # grafiklerin üstündeki araç çubuğunu gizle
INK = "#0f172a"        # açık temada çubuk rengi
DARK_BAR = "#e2e8f0"   # koyu temada aynı çubukların rengi
DARK_CURRENT = "#4b5875"  # koyu temada "mevcut durum" çubukları (senaryodan ayrılsın)
SAMPLE_DEVICES = {  # örnek ev: cihaz -> oda
    "Klima (inverter olmayan)": "Salon",
    "Buzdolabı (eski)": "Mutfak",
    "Akkor ampul": "Salon",
    "Televizyon": "Salon",
    "Çamaşır makinesi": "Banyo",
    "Elektrikli fırın": "Mutfak",
    "Modem": "Çalışma odası",
}

# Üç zamanlı tarifenin örnek fiyatları (TL/kWh); kullanıcı faturasındaki değerleri girer
EXAMPLE_TARIFF = {"day": 2.5, "peak": 3.75, "night": 1.5}

st.set_page_config(page_title="Future Home", page_icon=":material/bolt:", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)


# --- Yardımcılar ----------------------------------------------------------
@st.cache_data
def load_library():
    """data/devices.json'daki hazır cihazları {ad: cihaz bilgisi} olarak döndürür."""
    data = json.loads(LIBRARY_PATH.read_text(encoding="utf-8"))
    return {d["name"]: d for d in data["devices"]}


def sample_house(library):
    """Örnek ev: SAMPLE_DEVICES'taki cihazlar kütüphanedeki değerleriyle."""
    house = House()
    for name, room in SAMPLE_DEVICES.items():
        item = library[name]
        house.add_device(Device(name, float(item["power_w"]), float(item["hours_per_day"]), room=room))
    return house


@st.cache_resource
def get_storage():
    """Veritabanı (data/future_home.db); uygulama boyunca tek nesne. Demo hesapları yoksa oluşturulur."""
    storage = Storage()
    ensure_demo(storage, sample_house(load_library()))
    return storage


def get_home_id():
    """Giriş yapan kullanıcının seçili evi (account.require_account belirler)."""
    return st.session_state.home_id


def get_house():
    """Ev her çalıştırmada veritabanından okunur.

    Aynı evi kullanan başka biri cihaz eklediyse burada görünür; değişiklik de bu güncel
    kopyanın üzerine yapılıp hemen kaydedildiği için onun eklediği silinmez.
    """
    st.session_state.house = get_storage().load_house(get_home_id())
    return st.session_state.house


def persist():
    """Evdeki değişikliği veritabanına yazar; sayfa kapansa da kaybolmaz."""
    get_storage().save_house(get_home_id(), st.session_state.house)


def save_setting(key, widget_key):
    """Ayar kutusu değişince değeri eve kaydeder (ev halkı aynı ayarı görür)."""
    get_storage().set_setting(get_home_id(), key, st.session_state[widget_key])


def setting_input(box, label, key, default, **kwargs):
    """Değeri evin ayarlarında saklanan sayı kutusu."""
    return box.number_input(label, min_value=0.0, value=float(settings.get(key, default)), key=f"set_{key}",
                            on_change=save_setting, args=(key, f"set_{key}"), **kwargs)


def local_hour():
    """Kullanıcının tarayıcı saat dilimindeki saat; bilinmiyorsa sunucu saati."""
    try:
        return datetime.now(ZoneInfo(st.context.timezone)).hour
    except (TypeError, ValueError, OSError, KeyError):
        return datetime.now().hour


def transparent(fig):
    """Grafiğin arka planını şeffaf yapar; koyu temada yazı ve ızgara renklerini açar."""
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    fig = style(fig)
    if st.session_state.get("theme") == "dark":
        fig.update_layout(font_color="#cbd3e1", legend_font_color="#cbd3e1", hoverlabel=dict(bgcolor="#18213a", bordercolor="#2a3553",
                                                                font_color="#eef1f7"))
        fig.update_xaxes(gridcolor="#222c46", tickfont_color="#97a3bb", title_font_color="#97a3bb")
        fig.update_yaxes(gridcolor="#222c46", tickfont_color="#e6eaf2", title_font_color="#97a3bb")
        fig.update_traces(selector=dict(type="bar"), textfont_color="#97a3bb")
        for trace in fig.data:  # koyu lacivert çubuklar koyu zeminde kaybolmasın
            color = getattr(trace.marker, "color", None) if hasattr(trace, "marker") else None
            swap = {INK: DARK_BAR, CURRENT_COLOR.lower(): DARK_CURRENT}
            if isinstance(color, str):
                trace.marker.color = swap.get(color.lower(), color)
            elif isinstance(color, (list, tuple)):
                trace.marker.color = [swap.get(str(c).lower(), c) for c in color]
    return fig


def notify(kind, text):
    """Mesajı bir sonraki çalıştırmada göstermek üzere saklar."""
    st.session_state.message = (kind, text)


NEW_ROOM = "+ Yeni oda"


def room_picker(label, current, key):
    """Evin odalarından seçim; "+ Yeni oda" seçilirse ad sorulur. Seçilen oda adını (ya da None) döndürür."""
    rooms = get_storage().list_rooms(get_home_id())
    rooms += sorted({d.room for d in st.session_state.house.devices} - set(rooms))
    if current not in rooms:
        rooms.append(current)
    choice = st.selectbox(label, rooms + [NEW_ROOM], index=rooms.index(current), key=key)
    if choice == NEW_ROOM:
        return st.text_input("Yeni odanın adı", key=f"{key}_new", placeholder="ör. Balkon").strip() or None
    return choice


def try_add(house, name, power_w, hours_per_day, days_per_week=7, room=None):
    """Cihazı ekler; başarılıysa True döndürür, değilse hatayı mesaj olarak saklar."""
    if room is None:
        notify("error", "Yeni odanın adını yazın.")
        return False
    try:
        house.add_device(Device(name.strip(), power_w, hours_per_day, room=room, days_per_week=days_per_week))
        notify("success", f"{name.strip()} eve eklendi.")
        return True
    except ValueError as e:
        notify("error", str(e))
        return False


def load_sample(house, library):
    house.devices[:] = sample_house(library).devices
    notify("success", "Örnek ev yüklendi.")


def clear_switches():
    """Evi yenilerken 'hesaba dahil' anahtarlarını da sıfırla."""
    st.session_state.off = set()
    for key in [k for k in st.session_state if str(k).startswith("on_")]:
        del st.session_state[key]


def set_on(name):
    """Anahtar değişince cihazı hesaba kat / çıkar."""
    off = st.session_state.setdefault("off", set())
    if st.session_state[f"on_{name}"]:
        off.discard(name)
    else:
        off.add(name)


@st.cache_resource
def ai_cache():
    """Alınan yorumlar {istek metni: yorum} olarak saklanır; aynı soru tekrar sorulmaz.

    Sayfa yenilense de uygulama açık kaldığı sürece geçerlidir.
    """
    return {}


def ai_comment(label, key, signature, stream):
    """Butona basılınca yapay zekâ yorumunu ekrana akıtır; girdiler değişince eski yorum gösterilmez."""
    cache = ai_cache()
    if st.button(label, key=key, icon=":material/auto_awesome:"):
        if signature in cache:  # aynı istek daha önce yanıtlandı: beklemeden göster
            st.session_state[f"{key}_result"] = (signature, cache[signature])
        else:
            st.session_state.pop(f"{key}_result", None)
            try:
                with st.spinner("Yapay zekâ yorumluyor..."):
                    text = st.write_stream(stream())
                cache[signature] = text
                st.session_state[f"{key}_result"] = (signature, text)
                return  # metin zaten ekrana yazıldı
            except AdvisorError as e:
                st.error(str(e))
    saved = st.session_state.get(f"{key}_result")
    if saved and saved[0] == signature:
        st.markdown(saved[1])


def apply_to_house(new_house, message):
    """Senaryoyu eve uygular; eski cihaz adlarına bağlı seçimleri sıfırlar."""
    house.devices[:] = new_house.devices
    prefixes = ("sc_", "quick_", "edit_")
    for key in [k for k in st.session_state if str(k).startswith(prefixes)]:
        del st.session_state[key]
    st.session_state.off = {name for name in st.session_state.get("off", set())
                            if any(d.name == name for d in house.devices)}
    persist()
    notify("success", message)
    st.rerun()


user, homes = require_account(get_storage())
dark = st.session_state.get("theme") == "dark"
if dark:
    st.markdown(DARK_CSS, unsafe_allow_html=True)
house = get_house()
library = load_library()
settings = get_storage().get_settings(get_home_id())
off = st.session_state.setdefault("off", set())
active = House()
for _d in house.devices:
    if _d.name not in off:
        active.add_device(_d)

# --- Kenar çubuğu ----------------------------------------------------------
with st.sidebar:
    account_sidebar(get_storage(), user, homes)
    st.divider()
    st.subheader("Ayarlar")
    unit_price = setting_input(st, "Elektrik birim fiyatı (TL/kWh)", "unit_price", DEFAULT_UNIT_PRICE,
                               step=0.1, help="Faturanızdaki kWh başına fiyatı girin. Eviniz için kaydedilir.")
    st.divider()
    if st.button("Örnek evi yükle", icon=":material/home:", width="stretch"):
        clear_switches()
        load_sample(house, library)
        persist()
        st.rerun()
    if st.button("Evi sıfırla", icon=":material/delete:", width="stretch", disabled=not house.devices):
        clear_switches()
        house.devices.clear()
        persist()
        notify("success", "Ev sıfırlandı.")
        st.rerun()
    st.caption("Hesaplamalar: günlük kWh = W × saat ÷ 1000 × (haftalık gün ÷ 7); "
               "haftalık = günlük × 7, aylık = günlük × 30, yıllık = günlük × 365.")

# --- Profil ve ev halkı sayfaları ------------------------------------------------
if st.session_state.get("view") in ("profile", "household"):
    st.markdown(brand_html(), unsafe_allow_html=True)
    if "message" in st.session_state:
        st.toast(st.session_state.pop("message")[1], icon=":material/check_circle:")
    if st.session_state.view == "household":
        household_page(get_storage(), user, homes, house_monthly_kwh(active),
                       house_period_cost(active, unit_price, PERIODS["Aylık"]))
    else:
        profile_page(get_storage(), user, homes)
    st.stop()

# --- Üst bant ---------------------------------------------------------------
with st.container(key="top-bar", horizontal=True, horizontal_alignment="distribute",
                  vertical_alignment="center"):
    st.markdown(brand_html(f"{greeting(local_hour())}, {user['username']}"), unsafe_allow_html=True)
    with st.container(key="period-wrap", width="content"):
        period = st.segmented_control("Dönem", list(PERIODS), default="Aylık", key="period",
                                      label_visibility="collapsed") or "Aylık"
days = PERIODS[period]
unit = PERIOD_WORDS[period][1]  # "gün", "hafta", "ay", "yıl"

count = f"{len(active.devices)}/{len(house.devices)}"
if active.devices:
    rows_all = device_breakdown(active, unit_price)
    top = rows_all[0]
    say = (f"Faturanın <b>%{top['share_percent']:.0f}</b> kadarı tek bir cihazdan geliyor: <b>{top['name']}</b>."
           if top["share_percent"] >= 30 else f"En çok tüketen cihaz: <b>{top['name']}</b>.")
    shares = [(r["name"], r["share_percent"]) for r in rows_all]
    second = ((fmt_num(house_monthly_kwh(active)), "kWh / ay") if period == "Günlük"
              else (fmt_num(house_daily_kwh(active)), "kWh / gün"))
    hero = hero_html(fmt_money(house_period_cost(active, unit_price, days)),
                     [(fmt_num(house_period_kwh(active, days)), f"kWh / {unit}"), second,
                      (fmt_num(co2_kg(house_period_kwh(active, days))), f"kg CO₂ / {unit}"), (count, "cihaz")],
                     shares, say, period)
elif house.devices:
    hero = hero_html("0.00", [("0", f"kWh / {unit}"), (count, "cihaz")], None,
                     "Tüm cihazlar kapalı. Listeden açarak hesaba katın.", period)
else:
    hero = hero_html("—", [("—", f"kWh / {unit}"), ("0", "cihaz")], None,
                     "Cihazlarınızı ekleyin; faturanızın nereye gittiğini görün.", period)
st.markdown(hero, unsafe_allow_html=True)

if "message" in st.session_state:
    kind, text = st.session_state.pop("message")
    if kind == "success":
        st.toast(text, icon=":material/check_circle:")
    else:
        st.error(text)

tab_home, tab_advice, tab_add, tab_scenario = st.tabs([
    ":material/home: Evim", ":material/lightbulb: Öneriler", ":material/add_circle: Cihaz ekle",
    ":material/tune: Senaryolar"])

# --- 1. Evim ----------------------------------------------------------------
with tab_home:
    if not house.devices:
        with st.container(key="card-empty"):
            st.markdown(empty_state_html(), unsafe_allow_html=True)
            _, mid, _ = st.columns([3, 2, 3])
            if mid.button("Örnek evi yükle", icon=":material/home:", type="primary", width="stretch", key="sample_main"):
                load_sample(house, library)
                persist()
                st.rerun()
    else:
        rows = device_breakdown(house, unit_price, days)
        devices_by_name = {d.name: d for d in house.devices}
        main_col, side_col = st.columns([2.3, 1], gap="large")

        with main_col:
            st.markdown(f"#### Eviniz şu an <span class='fh-sub'>· {PERIOD_WORDS[period][0]} tüketim</span>",
                        unsafe_allow_html=True)
            st.markdown(house_scene_html(room_lights(house, active, unit_price, days), unit,
                                         house_daily_kwh(active)), unsafe_allow_html=True)

            cat = st.pills("Cihaz türü", CATS, default=CATS[0], label_visibility="collapsed",
                           key="cat_filter") or CATS[0]
            cat_idx = CATS.index(cat)

            st.markdown("#### En çok tüketenler")
            qa_cols = st.columns(3)
            for i, r in enumerate(rows[:3]):
                dev = devices_by_name[r["name"]]
                with qa_cols[i].container(key=f"qa-{i}"):
                    st.markdown(qcard_html(dev.name, dev.power_w, dev.hours_per_day,
                                           r["kwh"], r["share_percent"], unit), unsafe_allow_html=True)

            shown = [(i, r) for i, r in enumerate(rows)
                     if cat_idx == 0 or category_of(r["name"]) == cat_idx]
            with st.container(key="card-devices"):
                st.markdown(f'<div class="fh-rows-head"><h4>Tüm cihazlar · {len(shown)}</h4>'
                            '<span>Anahtar: hesaba kat</span></div>', unsafe_allow_html=True)
                biggest = rows[0]["monthly_kwh"] or 1
                if not shown:
                    st.caption("Bu türde cihaz yok. Başka bir tür seçin.")
                for i, r in shown:
                    device = devices_by_name[r["name"]]
                    is_off = device.name in off
                    with st.container(key=f"row-{i}" + ("-off" if is_off else "")):
                        c_name, c_bar, c_kwh, c_on, c_edit = st.columns(
                            [4.6, 1.9, 1.8, 0.8, 2.1], vertical_alignment="center")
                        c_name.markdown(row_name_html(device.name, device.power_w, device.hours_per_day, i == 0,
                                                      device.days_per_week, device.room),
                                        unsafe_allow_html=True)
                        c_bar.markdown(row_bar_html(r["share_percent"], r["monthly_kwh"] / biggest * 100, i == 0),
                                       unsafe_allow_html=True)
                        c_kwh.markdown(val_html(f"{fmt_num(r['kwh'])} kWh",
                                                f"{fmt_money(r['cost'])} TL/{unit}"), unsafe_allow_html=True)
                        c_on.toggle(f"{device.name} hesaba dahil", value=not is_off, key=f"on_{device.name}",
                                    label_visibility="collapsed", on_change=set_on, args=(device.name,))
                        with c_edit.popover("Düzenle", width="stretch"):
                            new_power = st.number_input(
                                "Güç (W)", min_value=0.0, value=float(device.power_w), step=10.0,
                                key=f"edit_power_{device.name}",
                            )
                            new_hours = st.number_input(
                                "Günlük kullanım (saat)", min_value=0.0, max_value=24.0,
                                value=float(device.hours_per_day), step=0.5,
                                key=f"edit_hours_{device.name}",
                            )
                            new_days = st.number_input(
                                "Haftada kaç gün", min_value=0, max_value=7,
                                value=int(round(device.days_per_week)), step=1,
                                key=f"edit_days_{device.name}",
                            )
                            new_room = room_picker("Oda", device.room, f"edit_room_{device.name}")
                            save, delete = st.columns(2)
                            if save.button("Kaydet", type="primary", key=f"save_{device.name}"):
                                if new_room is None:
                                    st.error("Yeni odanın adını yazın.")
                                else:
                                    house.update_device(device.name, power_w=new_power, hours_per_day=new_hours,
                                                        days_per_week=new_days, room=new_room)
                                    persist()
                                    for key in ("power", "hours", "days", "room"):
                                        st.session_state.pop(f"edit_{key}_{device.name}", None)
                                    st.session_state.pop(f"edit_room_{device.name}_new", None)
                                    notify("success", f"{device.name} güncellendi.")
                                    st.rerun()
                            if delete.button("Sil", key=f"delete_{device.name}"):
                                house.remove_device(device.name)
                                persist()
                                off.discard(device.name)
                                notify("success", f"{device.name} silindi.")
                                st.rerun()

            if active.devices:  # kapalı cihazlar üst banttaki gibi hesaba katılmaz
                ai_comment(
                    "Tüketimimi yorumla", "ai_house", build_summary_prompt(active, unit_price),
                    lambda: stream_house(active, unit_price),
                )

        with side_col:
            with st.container(key="card-quick"):
                st.markdown("#### Hızlı senaryo")
                pick_box = st.container()
                gauge_slot = st.empty()
                if active.devices:
                    names_on = [d.name for d in active.devices]
                    pick = pick_box.selectbox("Cihaz", names_on, key="quick_dev")
                    cur_h = active.get_device(pick).hours_per_day
                    new_h = st.slider("Günlük kullanım (saat)", 0.0, 24.0, float(cur_h), 0.5,
                                      key=f"quick_h_{pick}")
                    gauge_slot.markdown(gauge_html(new_h, cur_h, pick), unsafe_allow_html=True)
                    res = compare(active, change_hours(active, pick, new_hours=new_h), unit_price)
                    st.markdown(result_html(res.kwh_diff, res.cost_diff, res.percent_change, co2_kg(res.kwh_diff)),
                                unsafe_allow_html=True)
                else:
                    st.info("Önce listeden en az bir cihazı açın.")

        # Grafik tam genişlikte: dar yan sütunda cihaz adları kesiliyordu.
        if active.devices:
            with st.container(key="card-breakdown"):
                head, pick = st.columns([3, 2], vertical_alignment="center")
                by = pick.segmented_control("Grafik", ["Cihazlara göre", "Odalara göre"], default="Cihazlara göre",
                                            key="chart_by", label_visibility="collapsed") or "Cihazlara göre"
                title = {"Cihazlara göre": "Cihaza göre", "Odalara göre": "Odaya göre"}[by]
                head.markdown(f"#### {title} {PERIOD_WORDS[period][0]} tüketim")
                chart = room_chart if by == "Odalara göre" else breakdown_chart
                st.plotly_chart(transparent(chart(active, unit_price, days, unit)), key="chart_breakdown",
                                config=CHART_CONFIG)

            with st.container(key="card-carbon"):
                st.markdown("#### Karbon ayak izi ve aylık özet")
                biggest_row = device_breakdown(active, unit_price)[0]
                st.markdown(carbon_html(co2_kg(house_period_kwh(active, days)), unit,
                                        co2_kg(house_period_kwh(active, PERIODS["Yıllık"])),
                                        biggest_row["name"], biggest_row["share_percent"]), unsafe_allow_html=True)
                note, download = st.columns([3, 1.3], vertical_alignment="center", gap="large")
                factor = f"{CO2_KG_PER_KWH}".replace(".", ",")
                note.caption(f"1 kWh = {factor} kg CO₂ eşdeğeri (Enerji ve Tabii Kaynaklar Bakanlığı, 2023). "
                             "Özet dosyası açık cihazların aylık tüketim, maliyet ve karbon değerlerini içerir.")
                download.download_button("Aylık özeti indir", monthly_csv(active, unit_price),
                                         file_name=f"future-home-aylik-ozet-{datetime.now():%Y-%m}.csv", mime="text/csv",
                                         icon=":material/download:", width="stretch", on_click="ignore",
                                         help="CSV dosyası; Excel ile açılır.", key="download_csv")

# --- 2. Öneriler ------------------------------------------------------------
with tab_advice:
    if not active.devices:
        st.info("Öneri için önce evinize cihaz ekleyin ya da listeden en az bir cihazı açın.")
    else:
        # Hesaplar üst banttaki faturayla aynı evi kullanır: yalnızca açık cihazlar.
        names_off = {d.name for d in house.devices} - {d.name for d in active.devices}
        prices = {n: float(settings.get(f"price:{n}", d["price_tl"])) for n, d in library.items() if "price_tl" in d}
        facts = []  # yapay zekâya verilecek hazır cümleler

        with st.container(key="card-budget"):
            text_col, goal_col = st.columns([3, 1.3], vertical_alignment="center", gap="large")
            text_col.markdown("#### Bütçe hedefi")
            text_col.caption("Aylık faturanızın geçmemesini istediğiniz tutarı yazın; oraya götüren en kısa planı çıkaralım.")
            target = setting_input(goal_col, "En fazla (TL/ay)", "budget", 0, step=50.0, format="%.0f")
            if target > 0:
                plan = budget_plan(active, library, target, unit_price, prices, names_off)
                st.markdown(budget_html(plan), unsafe_allow_html=True)
                facts.append(f"Bütçe hedefi ayda {target:.0f} TL, şu anki fatura {plan.current_cost:.0f} TL, "
                             f"planla {plan.final_cost:.0f} TL")
                if plan.steps:
                    plan_co2 = co2_kg(house_period_kwh(active) - house_period_kwh(plan.new_house))
                    st.caption(f"Bu plan karbon ayak izinizi ayda {plan_co2:.1f} kg CO₂ azaltır.")
                    facts.append(f"Bu plan ayda {plan_co2:.0f} kg CO₂ azaltır")
                    if not plan.reached:
                        st.caption("Süreler en fazla yarıya indirildi. Daha fazlası için Senaryolar sekmesini deneyin.")
                    if plan.investment:
                        st.caption(f"Bu plan yaklaşık {fmt_price(plan.investment)} TL'lik cihaz alımı içeriyor "
                                   "(örnek fiyatlarla).")
                    if st.button("Planı eve uygula", icon=":material/check:", type="primary", key="apply_plan"):
                        kept = iter(plan.new_house.devices)  # açık cihazların sırası aynı kalır
                        merged = House([d if d.name in names_off else next(kept) for d in house.devices])
                        apply_to_house(merged, f"Plan uygulandı. Yeni aylık fatura {plan.final_cost:.2f} TL.")

        suggestions = all_suggestions(active, library, unit_price, names_off)
        with st.container(key="card-suggest"):
            st.markdown("#### Size özel öneriler")
            free = [s for s in suggestions if s.new_device is None]
            invest = [s for s in suggestions if s.new_device is not None]
            three_zone = bool(settings.get("three_zone", 0))
            tariff = {z: float(settings.get(f"tariff_{z}", EXAMPLE_TARIFF[z])) for z in ZONES}
            run_zone = list(ZONES)[int(settings.get("run_zone", 1))]
            shift = shift_advice(active, tariff, run_zone) if three_zone else None
            standby = standby_advice(active, library, unit_price)

            def advice_row(key, icon, title, text, saving, note, badge="", suggestion=None):
                """Tek öneri satırı; suggestion verilirse "Uygula" düğmesi çıkar."""
                with st.container(key=f"sug-{key}"):
                    left, mid, right = st.columns([4.2, 1.6, 1.5], vertical_alignment="center")
                    left.markdown(advice_html(icon, title, text, badge), unsafe_allow_html=True)
                    mid.markdown(saving_html(saving, note), unsafe_allow_html=True)
                    if suggestion is not None and right.button("Uygula", key=f"apply_sug_{key}",
                                                               icon=":material/bolt:", width="stretch"):
                        apply_to_house(apply_suggestion(house, suggestion),
                                       f"Öneri uygulandı: {title}. Aylık {saving:.2f} TL tasarruf.")
                    return right

            if free or shift or standby:
                st.markdown('<div class="fh-group">Para harcamadan</div>', unsafe_allow_html=True)
            if shift:
                machines = ", ".join(shift.devices)
                advice_row("shift", "moon", "Makineleri gece çalıştırın",
                           f"{machines}: {ZONES[run_zone][0].lower()} yerine 22.00-06.00 arasında.",
                           shift.monthly_saving, f"{shift.kwh:.0f} kWh ucuz saate kayar")
                facts.append(f"{machines} gece çalıştırılırsa ayda {shift.monthly_saving:.0f} TL kazanç")
            for i, s in enumerate(free):
                c = s.comparison
                advice_row(f"free-{i}", "clock", s.title, "Alışkanlık değişikliği, masrafı yok.", -c.cost_diff,
                           co2_note(-c.kwh_diff, co2_kg(-c.kwh_diff)), suggestion=s)
                facts.append(f"{s.title}: ayda {-c.cost_diff:.0f} TL ve {co2_kg(-c.kwh_diff):.0f} kg CO₂, masrafsız")
            if standby:
                devices_text = ", ".join(standby.devices)
                advice_row("standby", "plug", "Kullanmadığınızda fişten çekin",
                           f"{devices_text}: kapalıyken de az miktarda elektrik çeker. Anahtarlı priz işi kolaylaştırır.",
                           standby.monthly_saving, co2_note(standby.kwh, co2_kg(standby.kwh)))
                facts.append(f"{devices_text} fişten çekilirse ayda {standby.monthly_saving:.0f} TL")
            if invest:
                st.markdown('<div class="fh-group">Cihaz yenileyerek</div>', unsafe_allow_html=True)
            for i, s in enumerate(invest):
                c, new_name = s.comparison, s.new_device.name
                months = payback_months(prices[new_name], -c.cost_diff) if new_name in prices else None
                text = "Aynı süre kullanıldığında daha az elektrik harcar."
                if months is not None and months > LONG_PAYBACK_MONTHS:
                    text = "Yalnızca tasarruf için değmez; cihazı zaten yenileyecekseniz bunu seçin."
                badge = payback_html(months, QUICK_PAYBACK_MONTHS, LONG_PAYBACK_MONTHS) if months is not None else ""
                box = advice_row(f"new-{i}", "swap", s.title, text, -c.cost_diff,
                                 co2_note(-c.kwh_diff, co2_kg(-c.kwh_diff)), badge, s)
                if new_name in prices:
                    with box.popover(f"{fmt_price(prices[new_name])} TL", width="stretch"):
                        setting_input(st, f"{new_name} fiyatı (TL)", f"price:{new_name}", prices[new_name],
                                      step=50.0, format="%.0f", help="Örnek değerdir; baktığınız modelin fiyatını yazın.")
                    facts.append(f"{s.title}: ayda {-c.cost_diff:.0f} TL ve {co2_kg(-c.kwh_diff):.0f} kg CO₂, fiyatı {prices[new_name]:.0f} TL"
                                 + (f", kendini {payback_text(months)} öder" if months is not None else ""))
            if not (free or invest or shift or standby):
                st.info("Şu an önerecek bir şey yok; eviniz verimli görünüyor.")
            else:
                st.caption("Cihaz fiyatları örnektir; fiyat düğmesine basıp kendi değerinizi yazabilirsiniz. Aynı cihaza ait "
                           "iki önerinin tasarrufu toplanmaz. Gece tarifesi ve bekleme kazancı üstteki faturaya yansımaz. "
                           "Gece çalıştırmak tüketimi değiştirmediği için karbon hesabına da yansımaz.")
                ai_comment("Önerileri yorumla", "ai_advice", build_advice_prompt(facts), lambda: stream_advice(facts))

        with st.container(key="card-tariff"):
            text_col, switch_col = st.columns([3, 1.3], vertical_alignment="center", gap="large")
            text_col.markdown("#### Üç zamanlı tarife")
            text_col.caption("Elektriğin fiyatı saate göre değişir. Bu tarifedeyseniz açın; "
                             "makineleri gece çalıştırmanın kazancını hesaplayalım.")
            switch_col.toggle("Bu tarifedeyim", value=three_zone, key="set_three_zone",
                              on_change=save_setting, args=("three_zone", "set_three_zone"))
            if three_zone:
                st.markdown(day_strip_html(ZONES, tariff, local_hour()), unsafe_allow_html=True)
                cols = st.columns(4)
                for col, (z, (label, start, end)) in zip(cols, ZONES.items()):
                    setting_input(col, f"{label} {start:02d}-{end:02d} (TL)", f"tariff_{z}", EXAMPLE_TARIFF[z], step=0.1)
                cols[3].selectbox("Makineler şu an", range(len(ZONES)), index=list(ZONES).index(run_zone),
                                  format_func=lambda i: list(ZONES.values())[i][0], key="set_run_zone",
                                  on_change=save_setting, args=("run_zone", "set_run_zone"),
                                  help="Çamaşır, bulaşık ve kurutma makinelerini genelde hangi saatlerde çalıştırıyorsunuz?")
                st.caption("Fiyatlar örnektir; faturanızdaki üç birim fiyatı yazın.")

# --- 3. Cihaz ekle ----------------------------------------------------------
with tab_add:
    with st.container(key="card-add"):
        st.markdown("#### Evinize cihaz ekleyin")
        mode = st.segmented_control(
            "Ekleme yöntemi", ["Kütüphaneden seç", "Elle ekle"],
            default="Kütüphaneden seç", key="add_mode", label_visibility="collapsed",
        )
        form_col, preview_col = st.columns([3, 2], gap="large")
        with form_col:
            if mode == "Elle ekle":
                name = st.text_input("Cihaz adı", key="manual_name", placeholder="ör. Akvaryum")
                defaults = {"power_w": 100.0, "hours_per_day": 1.0}
                key_suffix = "manual"
            else:
                choice = st.selectbox(
                    "Cihaz", list(library),
                    key="lib_choice",
                )
                name = st.text_input(
                    "Evdeki adı", value=choice, key=f"lib_name_{choice}",
                    help="Aynı cihazdan iki tane varsa farklı ad verin (ör. 'Salon kliması').",
                )
                defaults = library[choice]
                key_suffix = choice
            room = room_picker("Oda", default_room(choice if mode != "Elle ekle" else name or ""),
                               f"room_{key_suffix}")
            c1, c2, c3 = st.columns(3)
            power = c1.number_input(
                "Güç (W)", min_value=0.0, value=float(defaults["power_w"]), step=10.0,
                key=f"power_{key_suffix}",
            )
            hours = c2.number_input(
                "Günlük kullanım (saat)", min_value=0.0, max_value=24.0,
                value=float(defaults["hours_per_day"]), step=0.5, key=f"hours_{key_suffix}",
            )
            use_days = c3.number_input(
                "Haftada kaç gün", min_value=0, max_value=7, value=7, step=1,
                key=f"days_{key_suffix}", help="Her gün kullanılmayan cihazlar için (ör. çamaşır makinesi 3).",
            )
            if st.button("Eve ekle", icon=":material/add:", type="primary", key="add_button"):
                if try_add(house, name or "", power, hours, use_days, room):
                    persist()
                    if mode == "Elle ekle":  # başarılıysa formu temizle; hata varsa yazılanlar kalsın
                        st.session_state.pop("manual_name", None)
                        st.session_state.pop("room_manual_new", None)
                st.rerun()
        with preview_col:
            preview = Device(name.strip() or "Yeni cihaz", power, hours, days_per_week=use_days)
            st.markdown(
                preview_html(period_kwh(preview, days), period_kwh(preview, days) * unit_price, unit),
                unsafe_allow_html=True,
            )

# --- 4. Senaryolar ----------------------------------------------------------
with tab_scenario:
    if not house.devices:
        st.info("Senaryo denemek için önce evinize cihaz ekleyin ya da örnek evi yükleyin.")
    else:
        names = [d.name for d in house.devices]
        with st.container(key="card-scenario"):
            st.markdown("#### Şunu değiştirirsem ne olur?")
            kind = st.segmented_control(
                "Senaryo türü", ["Kullanım süresini değiştir", "Cihazı değiştir"],
                default="Kullanım süresini değiştir", key="scenario_kind",
                label_visibility="collapsed",
            )
            controls, result_col = st.columns([2, 3], gap="large")
            with controls:
                new_house = None
                if kind == "Cihazı değiştir":
                    old_name = st.selectbox("Değiştirilecek cihaz", names, key="sc_rep_old")
                    options = list(library)
                    # Varsayılan seçim evde olmayan ilk cihaz olsun; yoksa "zaten var" hatası çıkar.
                    first_free = next((i for i, n in enumerate(options) if n not in names), 0)
                    new_choice = st.selectbox(
                        "Yerine (kütüphaneden)", options, index=first_free, key="sc_rep_new",
                    )
                    keep = st.checkbox("Eski cihazın kullanım süresini koru", value=True,
                                       key="sc_rep_keep")
                    item = library[new_choice]
                    try:
                        replacement = Device(new_choice, float(item["power_w"]),
                                             float(item["hours_per_day"]))
                        new_house = replace_device(house, old_name, replacement, keep_hours=keep)
                        description = f"{old_name} yerine {new_choice}"
                    except ValueError as e:
                        st.error(str(e))
                else:
                    target = st.selectbox("Cihaz", names, key="sc_hours_device")
                    current_hours = house.get_device(target).hours_per_day
                    new_hours_value = st.slider(
                        f"Günlük kullanım (saat) — şu an {current_hours:g}", 0.0, 24.0,
                        float(current_hours), 0.5, key=f"sc_hours_{target}",
                    )
                    new_house = change_hours(house, target, new_hours=new_hours_value)
                    description = (f"{target}: günlük kullanım {current_hours:g} saatten "
                                   f"{new_hours_value:g} saate")
            with result_col:
                if new_house is not None:
                    result = compare(house, new_house, unit_price)
                    st.markdown(
                        result_html(result.kwh_diff, result.cost_diff, result.percent_change,
                                    co2_kg(result.kwh_diff)),
                        unsafe_allow_html=True,
                    )
                    m1, m2 = st.columns(2)
                    delta_color = "inverse" if abs(result.kwh_diff) >= 0.05 else "off"
                    m1.metric("Senaryoda aylık tüketim", f"{result.new_kwh:.1f} kWh",
                              f"{result.kwh_diff:+.1f} kWh", delta_color=delta_color)
                    m2.metric("Senaryoda aylık maliyet", f"{result.new_cost:.2f} TL",
                              f"{result.cost_diff:+.2f} TL", delta_color=delta_color)
                    ai_comment(
                        "Senaryoyu yorumla", "ai_scenario",
                        build_scenario_prompt(description, result),
                        lambda: stream_scenario(description, result),
                    )
                    if abs(result.kwh_diff) >= 0.05 and st.button(
                        "Bu senaryoyu eve uygula", icon=":material/check:", type="primary",
                        key="apply_custom",
                    ):
                        apply_to_house(new_house, f"Senaryo uygulandı: {description}.")

        if new_house is not None:
            with st.container(key="card-scenario-charts"):
                st.markdown("#### Mevcut durum ve senaryo")
                left, right = st.columns([1, 2], gap="large")
                totals = go.Figure(go.Bar(
                    x=["Mevcut", "Senaryo"], y=[result.current_cost, result.new_cost],
                    text=[f"{result.current_kwh:.1f} kWh", f"{result.new_kwh:.1f} kWh"],
                    textposition="outside", textangle=0, cliponaxis=False,
                    marker_color=[CURRENT_COLOR,
                                  "#0f7b4f" if result.cost_diff < 0 else RED if result.cost_diff > 0 else CURRENT_COLOR],
                ))
                totals.update_layout(yaxis_title="Aylık maliyet (TL)", height=340,
                                     margin=dict(t=30, l=70, r=10, b=40))
                left.plotly_chart(transparent(totals), key="chart_totals", config=CHART_CONFIG)
                right.plotly_chart(transparent(scenario_device_chart(house, new_house)),
                                   key="chart_devices", config=CHART_CONFIG)
