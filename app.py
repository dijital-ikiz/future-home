"""Future Home — Streamlit arayüzü.

Çalıştırmak için: streamlit run app.py
"""

import json
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from account import account_sidebar, require_account
from ai.advisor import (
    AdvisorError,
    build_scenario_prompt,
    build_summary_prompt,
    stream_house,
    stream_scenario,
)
from charts import CURRENT_COLOR, RED, style, breakdown_chart, scenario_device_chart
from core.calculator import (
    DEFAULT_UNIT_PRICE,
    device_breakdown,
    house_daily_kwh,
    house_monthly_cost,
    house_monthly_kwh,
    monthly_cost,
    monthly_kwh,
)
from core.models import Device, House
from core.demo import ensure_demo
from core.storage import Storage
from core.scenarios import change_hours, compare, replace_device
from core.suggestions import apply_suggestion, suggest_scenarios
from ui import (
    CATS,
    CSS,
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
    suggestion_saving_html,
    tip_html,
    val_html,
)

LIBRARY_PATH = Path(__file__).parent / "data" / "devices.json"
CHART_CONFIG = {"displayModeBar": False}  # grafiklerin üstündeki araç çubuğunu gizle
SAMPLE_DEVICES = {  # örnek ev: cihaz -> oda
    "Klima (inverter olmayan)": "Salon",
    "Buzdolabı (eski)": "Mutfak",
    "Akkor ampul": "Salon",
    "Televizyon": "Salon",
    "Çamaşır makinesi": "Banyo",
    "Elektrikli fırın": "Mutfak",
    "Modem": "Çalışma odası",
}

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


def transparent(fig):
    """Grafiğin arka planını şeffaf yapar; beyaz kartın üstünde temiz dursun."""
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return style(fig)


def notify(kind, text):
    """Mesajı bir sonraki çalıştırmada göstermek üzere saklar."""
    st.session_state.message = (kind, text)


def try_add(house, name, power_w, hours_per_day, days_per_week=7):
    try:
        house.add_device(Device(name.strip(), power_w, hours_per_day, days_per_week=days_per_week))
        notify("success", f"{name.strip()} eve eklendi.")
    except ValueError as e:
        notify("error", str(e))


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
house = get_house()
library = load_library()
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
    unit_price = st.number_input(
        "Elektrik birim fiyatı (TL/kWh)", min_value=0.0, value=DEFAULT_UNIT_PRICE,
        step=0.1, help="Faturanızdaki kWh başına fiyatı girin.",
    )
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
    st.caption("Hesaplamalar: günlük kWh = W × saat ÷ 1000 × (haftalık gün ÷ 7), aylık = günlük × 30.")

# --- Üst bant ---------------------------------------------------------------
if active.devices:
    rows_all = device_breakdown(active, unit_price)
    top = rows_all[0]
    say = (f"Faturanın <b>%{top['share_percent']:.0f}</b> kadarı tek bir cihazdan geliyor: <b>{top['name']}</b>."
           if top["share_percent"] >= 30 else f"En çok tüketen cihaz: <b>{top['name']}</b>.")
    shares = [(r["name"], r["share_percent"]) for r in rows_all]
    hero = hero_html(f"{house_monthly_cost(active, unit_price):.2f}", f"{house_monthly_kwh(active):.1f}",
                     f"{house_daily_kwh(active):.2f}", f"{len(active.devices)}/{len(house.devices)}", shares, say)
elif house.devices:
    hero = hero_html("0.00", "0.0", "0.00", f"0/{len(house.devices)}", None,
                     "Tüm cihazlar kapalı. Listeden açarak hesaba katın.")
else:
    hero = hero_html("—", "—", "—", "0", None, "Cihazlarınızı ekleyin; faturanızın nereye gittiğini görün.")
st.markdown(hero, unsafe_allow_html=True)

if "message" in st.session_state:
    kind, text = st.session_state.pop("message")
    if kind == "success":
        st.toast(text, icon=":material/check_circle:")
    else:
        st.error(text)

tab_home, tab_add, tab_scenario = st.tabs([":material/home: Evim", ":material/add_circle: Cihaz ekle", ":material/tune: Senaryolar"])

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
        rows = device_breakdown(house, unit_price)
        devices_by_name = {d.name: d for d in house.devices}
        main_col, side_col = st.columns([2.3, 1], gap="large")

        with main_col:
            cat = st.pills("Cihaz türü", CATS, default=CATS[0], label_visibility="collapsed",
                           key="cat_filter") or CATS[0]
            cat_idx = CATS.index(cat)

            st.markdown("#### En çok tüketenler")
            qa_cols = st.columns(3)
            for i, r in enumerate(rows[:3]):
                dev = devices_by_name[r["name"]]
                with qa_cols[i].container(key=f"qa-{i}"):
                    st.markdown(qcard_html(dev.name, dev.power_w, dev.hours_per_day,
                                           r["monthly_kwh"], r["share_percent"]), unsafe_allow_html=True)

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
                            [3.6, 2.6, 1.7, 0.7, 2.1], vertical_alignment="center")
                        c_name.markdown(row_name_html(device.name, device.power_w, device.hours_per_day, i == 0,
                                                      device.days_per_week, device.room),
                                        unsafe_allow_html=True)
                        c_bar.markdown(row_bar_html(r["share_percent"], r["monthly_kwh"] / biggest * 100, i == 0),
                                       unsafe_allow_html=True)
                        c_kwh.markdown(val_html(f"{r['monthly_kwh']:.1f} kWh",
                                                f"{r['monthly_cost']:.2f} TL/ay"), unsafe_allow_html=True)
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
                            save, delete = st.columns(2)
                            if save.button("Kaydet", type="primary", key=f"save_{device.name}"):
                                house.update_device(device.name, power_w=new_power, hours_per_day=new_hours,
                                                    days_per_week=new_days)
                                persist()
                                for field in ("power", "hours", "days"):
                                    st.session_state.pop(f"edit_{field}_{device.name}", None)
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
                    st.markdown(result_html(res.kwh_diff, res.cost_diff, res.percent_change),
                                unsafe_allow_html=True)
                else:
                    st.info("Önce listeden en az bir cihazı açın.")

        # Grafik tam genişlikte: dar yan sütunda cihaz adları kesiliyordu.
        if active.devices:
            with st.container(key="card-breakdown"):
                st.markdown("#### Cihaza göre tüketim")
                st.plotly_chart(transparent(breakdown_chart(active, unit_price)), key="chart_breakdown",
                                config=CHART_CONFIG)

# --- 2. Cihaz ekle ----------------------------------------------------------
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
            c1, c2, c3 = st.columns(3)
            power = c1.number_input(
                "Güç (W)", min_value=0.0, value=float(defaults["power_w"]), step=10.0,
                key=f"power_{key_suffix}",
            )
            hours = c2.number_input(
                "Günlük kullanım (saat)", min_value=0.0, max_value=24.0,
                value=float(defaults["hours_per_day"]), step=0.5, key=f"hours_{key_suffix}",
            )
            days = c3.number_input(
                "Haftada kaç gün", min_value=0, max_value=7, value=7, step=1,
                key=f"days_{key_suffix}", help="Her gün kullanılmayan cihazlar için (ör. çamaşır makinesi 3).",
            )
            if st.button("Eve ekle", icon=":material/add:", type="primary", key="add_button"):
                try_add(house, name or "", power, hours, days)
                persist()
                if mode == "Elle ekle":
                    st.session_state.pop("manual_name", None)
                st.rerun()
        with preview_col:
            preview = Device(name.strip() or "Yeni cihaz", power, hours, days_per_week=days)
            st.markdown(
                preview_html(monthly_kwh(preview), monthly_cost(preview, unit_price)),
                unsafe_allow_html=True,
            )

# --- 3. Senaryolar ----------------------------------------------------------
with tab_scenario:
    if not house.devices:
        st.info("Senaryo denemek için önce evinize cihaz ekleyin ya da örnek evi yükleyin.")
    else:
        names = [d.name for d in house.devices]
        suggestions = suggest_scenarios(house, library, unit_price)
        if suggestions:
            with st.container(key="card-suggest"):
                st.markdown("#### Önerilen senaryolar")
                st.caption("En çok tasarruf sağlayan değişiklikler. Tek tıkla evinize uygulayabilirsiniz.")
                for i, sug in enumerate(suggestions):
                    c = sug.comparison
                    with st.container(key=f"sug-{i}"):
                        text_col, save_col, btn_col = st.columns([3.2, 2, 1.6], vertical_alignment="center")
                        text_col.markdown(f"**{sug.title}**")
                        save_col.markdown(suggestion_saving_html(-c.cost_diff, -c.kwh_diff, -c.percent_change),
                                          unsafe_allow_html=True)
                        if btn_col.button("Uygula", key=f"apply_sug_{i}", icon=":material/bolt:",
                                          width="stretch"):
                            apply_to_house(apply_suggestion(house, sug),
                                           f"Öneri uygulandı: {sug.title}. Aylık {-c.cost_diff:.2f} TL tasarruf.")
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
                        result_html(result.kwh_diff, result.cost_diff, result.percent_change),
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
