"""Giriş, kayıt ve ev seçimi ekranları (Issue #27).

Hesap ve ev işlemlerinin kendisi core/auth.py'dedir; bu dosya yalnızca ekranları çizer.
"""

import secrets
from html import escape

import streamlit as st

from core import auth
from core.calculator import per_person
from core.demo import DEMO_MEMBER, DEMO_OWNER, DEMO_PASSWORD
from ui import (
    LOGIN_CSS,
    account_html,
    brand_html,
    fmt_money,
    fmt_num,
    form_head_html,
    household_head_html,
    household_html,
    login_hero_html,
    members_html,
    profile_head_html,
)

ROLE_NAMES = {"owner": "sahip", "member": "üye"}


def _start_session(user, home_id=None):
    """Önceki oturumdan kalan her şeyi temizleyip kullanıcıyı içeri alır."""
    theme = st.session_state.get("theme") if st.session_state.get("user") == user else None
    for key in list(st.session_state):
        del st.session_state[key]
    st.session_state.user = user
    if theme:  # aynı kullanıcı ev değiştiriyorsa tema yeniden okunmasın
        st.session_state.theme = theme
    if home_id is not None:
        st.session_state.home_id = home_id


def _try_login(storage, username, password):
    try:
        _start_session(auth.login(storage, username, password))
        st.rerun()
    except auth.AuthError as e:
        st.error(str(e))


def _login_screen(storage):
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)
    hero_col, form_col = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    with hero_col.container(key="login-hero"):
        st.markdown(login_hero_html(), unsafe_allow_html=True)
    with form_col.container(key="card-login"):
        mode = st.segmented_control("Hesap", ["Giriş yap", "Kayıt ol"], default="Giriş yap",
                                    key="auth_mode", label_visibility="collapsed")
        if mode == "Kayıt ol":
            st.markdown(form_head_html("Hesap oluşturun", "Bir dakikada evinizi kurun."), unsafe_allow_html=True)
            with st.form("register_form", border=False):
                username = st.text_input("Kullanıcı adı", key="reg_user", placeholder="ör. ayse")
                password = st.text_input("Şifre", type="password", key="reg_pass",
                                         placeholder=f"En az {auth.MIN_PASSWORD_LENGTH} karakter")
                again = st.text_input("Şifre (tekrar)", type="password", key="reg_pass2")
                if st.form_submit_button("Kayıt ol", type="primary", width="stretch", key="reg_submit",
                                         icon=":material/person_add:"):
                    if password != again:
                        st.error("Şifreler aynı değil.")
                    else:
                        try:
                            _start_session(auth.register(storage, username, password))
                            st.rerun()
                        except auth.AuthError as e:
                            st.error(str(e))
        else:
            st.markdown(form_head_html("Tekrar hoş geldiniz", "Evinizin tüketimine kaldığınız yerden bakın."),
                        unsafe_allow_html=True)
            with st.form("login_form", border=False):
                username = st.text_input("Kullanıcı adı", key="login_user", placeholder="Kullanıcı adınız")
                password = st.text_input("Şifre", type="password", key="login_pass", placeholder="Şifreniz")
                if st.form_submit_button("Giriş yap", type="primary", width="stretch", key="login_submit",
                                         icon=":material/login:"):
                    _try_login(storage, username, password)
        st.markdown('<div class="fh-or">ya da</div>', unsafe_allow_html=True)
        if st.button("Demo evine göz at", icon=":material/bolt:", width="stretch", key="demo_login"):
            _try_login(storage, DEMO_OWNER, DEMO_PASSWORD)
        st.caption(f"Demo hesapları: **{DEMO_OWNER}** ve **{DEMO_MEMBER}**, şifre **{DEMO_PASSWORD}**. "
                   "İkisi aynı evi paylaşır; iki sekmede açıp deneyebilirsiniz.")


def _join_form(storage, user, key):
    """Ev koduyla katılma formu; başarılı olursa o eve geçer."""
    with st.form(f"join_{key}", border=False):
        code = st.text_input("Ev kodu", max_chars=6, key=f"join_code_{key}", placeholder="ör. K7M2QX")
        if st.form_submit_button("Eve katıl", type="primary", width="stretch", key=f"join_submit_{key}"):
            try:
                _start_session(user, auth.join_home(storage, user["id"], code.strip()))
                st.rerun()
            except auth.AuthError as e:
                st.error(str(e))


def _create_form(storage, user, key):
    with st.form(f"create_{key}", border=False):
        name = st.text_input("Evin adı", value="Evim", key=f"home_name_{key}")
        if st.form_submit_button("Evi oluştur", type="primary", width="stretch", key=f"create_submit_{key}"):
            try:
                _start_session(user, auth.create_own_home(storage, user["id"], name.strip() or "Evim"))
                st.rerun()
            except ValueError as e:
                st.error(str(e))


def _home_setup_screen(storage, user):
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)
    with st.container(key="card-setup"):
        st.markdown(brand_html(), unsafe_allow_html=True)
        st.markdown(f"#### Hoş geldin, {user['username']}")
        st.write("Kendi evini kur ya da ev halkından aldığın kodla onların evine katıl.")
        new_tab, join_tab = st.tabs(["Yeni ev kur", "Bir eve katıl"])
        with new_tab:
            _create_form(storage, user, "setup")
        with join_tab:
            _join_form(storage, user, "setup")
        if st.button("Çıkış yap", icon=":material/logout:", key="logout_setup"):
            logout()


def logout():
    for key in list(st.session_state):
        del st.session_state[key]
    st.rerun()


def require_account(storage):
    """Giriş yapılmamışsa giriş ekranını, evi yoksa ev kurma ekranını gösterip durur.

    Girişli ve evi olan kullanıcı için (kullanıcı, evler) döndürür;
    seçili ev st.session_state.home_id'dedir.
    """
    user = st.session_state.get("user")
    if user is None:
        _login_screen(storage)
        st.stop()
    if "theme" not in st.session_state:  # kullanıcının kayıtlı tema tercihi
        st.session_state.theme = storage.get_user(user["id"])["theme"]
    homes = storage.homes_of_user(user["id"])
    if not homes:
        _home_setup_screen(storage, user)
        st.stop()
    if st.session_state.get("home_id") not in {h["id"] for h in homes}:
        st.session_state.home_id = homes[0]["id"]
    return user, homes


def home_labels(homes):
    """Ev seçim kutusunun etiketleri: {id: ad}. Aynı adlı evler koduyla ayrılır.

    Streamlit seçimi etikete göre eşleştirir; etiketler aynı olursa yanlış ev açılır.
    """
    names = [h["name"] for h in homes]
    return {h["id"]: f"{h['name']} ({h['invite_code']})" if names.count(h["name"]) > 1 else h["name"] for h in homes}


def account_sidebar(storage, user, homes):
    """Kenar çubuğundaki hesap bölümü: ev seçimi, ev kodu, üyeler, çıkış."""
    home_id = st.session_state.home_id
    home = next(h for h in homes if h["id"] == home_id)
    st.markdown(account_html(user["username"], home["name"], ROLE_NAMES[home["role"]]), unsafe_allow_html=True)
    if len(homes) > 1:
        ids = [h["id"] for h in homes]
        labels = home_labels(homes)
        picked = st.selectbox("Ev", ids, index=ids.index(home_id), format_func=labels.get,
                              key=_fresh_key("home_pick"))
        if picked != home_id:
            view = st.session_state.get("view")
            _start_session(user, picked)
            st.session_state.view = view  # açık sayfada kal (ör. ev halkı)
            st.rerun()
    members = storage.members_of_home(home_id)
    st.markdown(members_html([(m["username"], ROLE_NAMES[m["role"]]) for m in members]), unsafe_allow_html=True)
    if st.button("Ev halkını gör", icon=":material/group:", width="stretch", key="open_household"):
        st.session_state.view = "household"
        st.rerun()
    st.markdown('<div class="fh-side-lab">Davet kodu</div>', unsafe_allow_html=True)
    st.code(home["invite_code"], language=None)
    st.caption("Bu kodu paylaşarak ev halkını bu eve davet edin.")
    with st.popover("Başka ev", icon=":material/add_home:", width="stretch"):
        join_tab, new_tab = st.tabs(["Eve katıl", "Yeni ev kur"])
        with join_tab:
            _join_form(storage, user, "side")
        with new_tab:
            _create_form(storage, user, "side")
    theme = st.session_state.get("theme", "light")
    toggle_key = _fresh_key("dark_toggle")
    st.toggle("Koyu tema", value=theme == "dark", key=toggle_key,
              on_change=_toggle_theme, args=(storage, user["id"], toggle_key))
    prof, out = st.columns(2)
    if prof.button("Profil", icon=":material/person:", width="stretch", key="open_profile"):
        st.session_state.view = "profile"
        st.rerun()
    if out.button("Çıkış", icon=":material/logout:", width="stretch", key="logout"):
        logout()


def _fresh_key(name):
    """Tema ya da ev her değiştiğinde yenilenen anahtar.

    Anahtar aynı kalırsa tarayıcı kontrolün eski seçimini geri gönderir ve değişiklik geri alınır.
    """
    return f"{name}_{st.session_state.setdefault('key_token', secrets.token_hex(4))}"


def _set_theme(storage, user_id, theme):
    st.session_state.theme = theme
    st.session_state.pop("key_token", None)
    storage.set_theme(user_id, theme)


def _toggle_theme(storage, user_id, key):
    _set_theme(storage, user_id, "dark" if st.session_state[key] else "light")


def _pick_theme(storage, user_id, key):
    choice = st.session_state[key]
    if choice:  # seçili düğmeye yeniden basılırsa None gelir
        _set_theme(storage, user_id, "dark" if choice == "Koyu" else "light")


def household_page(storage, user, homes, monthly_kwh, monthly_cost):
    """Ev halkı sayfası: üyeler, kişi başı tüketim ve davet kodu. Tutarlar açık cihazlara göredir."""
    home = next(h for h in homes if h["id"] == st.session_state.home_id)
    members = storage.members_of_home(home["id"])
    if st.button("Panele dön", icon=":material/arrow_back:", key="close_household"):
        st.session_state.view = None
        st.rerun()
    st.markdown(household_head_html(home["name"], len(members), [
        (f"{fmt_money(per_person(monthly_cost, len(members)))} TL", "kişi başı aylık fatura"),
        (f"{fmt_num(per_person(monthly_kwh, len(members)))} kWh", "kişi başı aylık tüketim"),
    ]), unsafe_allow_html=True)

    with st.container(key="card-household"):
        st.markdown("#### Ev halkı")
        people = []
        for m in members:
            since = ".".join(reversed(m["joined_at"][:10].split("-"))) if m["joined_at"] else ""
            people.append((m["username"], ROLE_NAMES[m["role"]].capitalize(),
                           f"Katılım: {since}" if since else "", m["id"] == user["id"]))
        st.markdown(household_html(people), unsafe_allow_html=True)
        st.caption("Evdeki herkes aynı cihazları ve ayarları görür, değiştirebilir. "
                   "Kişi başı değerler yalnızca bu listedeki üyelere bölünür.")

    with st.container(key="card-invite"):
        text_col, code_col = st.columns([3, 1.3], vertical_alignment="center", gap="large")
        text_col.markdown("#### Birini davet edin")
        text_col.caption("Kodu paylaşın. Kayıt olduktan sonra \"Bir eve katıl\" bölümüne yazması yeterli.")
        code_col.code(home["invite_code"], language=None)


def profile_page(storage, user, homes):
    """Profil sayfası: kullanıcı adı, şifre, görünüm ve evler."""
    info = storage.get_user(user["id"])
    since = info["created_at"][:10].split("-")
    if st.button("Panele dön", icon=":material/arrow_back:", key="close_profile"):
        st.session_state.view = None
        st.rerun()
    st.markdown(profile_head_html(user["username"], ".".join(reversed(since)), len(homes)), unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")
    with left.container(key="card-pf-name"):
        st.markdown("#### Kullanıcı adı")
        with st.form("pf_name", border=False):
            new_name = st.text_input("Yeni kullanıcı adı", value=user["username"], key="pf_username")
            if st.form_submit_button("Kaydet", type="primary", key="pf_name_save"):
                try:
                    user["username"] = auth.change_username(storage, user["id"], new_name)
                    st.session_state.message = ("success", "Kullanıcı adı güncellendi.")
                    st.rerun()
                except auth.AuthError as e:
                    st.error(str(e))
    with right.container(key="card-pf-pass"):
        st.markdown("#### Şifre")
        with st.form("pf_pass", border=False, clear_on_submit=True):
            current = st.text_input("Mevcut şifre", type="password", key="pf_current")
            new = st.text_input("Yeni şifre", type="password", key="pf_new",
                                placeholder=f"En az {auth.MIN_PASSWORD_LENGTH} karakter")
            again = st.text_input("Yeni şifre (tekrar)", type="password", key="pf_again")
            if st.form_submit_button("Şifreyi değiştir", type="primary", key="pf_pass_save"):
                if new != again:
                    st.error("Yeni şifreler aynı değil.")
                else:
                    try:
                        auth.change_password(storage, user["id"], current, new)
                        st.success("Şifre değiştirildi.")
                    except auth.AuthError as e:
                        st.error(str(e))

    left, right = st.columns(2, gap="large")
    with left.container(key="card-pf-look"):
        st.markdown("#### Görünüm")
        st.caption("Tercihiniz hesabınıza kaydedilir; bir sonraki girişte de aynı tema açılır.")
        theme_key = _fresh_key("pf_theme")
        st.segmented_control("Tema", ["Açık", "Koyu"], key=theme_key, label_visibility="collapsed",
                             default="Koyu" if st.session_state.get("theme") == "dark" else "Açık",
                             on_change=_pick_theme, args=(storage, user["id"], theme_key))
    with right.container(key="card-pf-homes"):
        st.markdown("#### Evlerim")
        for h in homes:
            row, act = st.columns([3, 1.3], vertical_alignment="center")
            row.markdown(f'<div class="fh-home-row"><div><b>{escape(h["name"])}</b><br>'
                         f'<span>{ROLE_NAMES[h["role"]]} · kod {h["invite_code"]}</span></div></div>',
                         unsafe_allow_html=True)
            if h["role"] == "owner":
                with act.popover("Düzenle", width="stretch"):
                    _edit_home(storage, user, h)
            elif act.button("Ayrıl", key=f"leave_{h['id']}", width="stretch"):
                auth.leave_home(storage, user["id"], h["id"])
                _home_removed(user, h["id"], f"{h['name']} evinden ayrıldınız.")
        st.caption("Evin sahibi evden ayrılamaz; üyeler istedikleri zaman ayrılabilir.")


def _home_removed(user, home_id, message):
    """Ev silinince ya da evden ayrılınca profil sayfasında kalır; o ev açıksa başka eve geçer."""
    current = st.session_state.home_id
    _start_session(user, None if current == home_id else current)
    st.session_state.view = "profile"
    st.session_state.message = ("success", message)
    st.rerun()


def _edit_home(storage, user, home):
    """Evin sahibi için ad değiştirme ve silme."""
    home_id = home["id"]
    with st.form(f"rename_{home_id}", border=False):
        name = st.text_input("Evin adı", value=home["name"], max_chars=40, key=f"rename_name_{home_id}")
        if st.form_submit_button("Adı kaydet", type="primary", width="stretch", key=f"rename_save_{home_id}"):
            try:
                auth.rename_home(storage, user["id"], home_id, name)
                st.session_state.pop("key_token", None)  # ev seçim kutusu yeni adı göstersin
                st.session_state.message = ("success", "Evin adı güncellendi.")
                st.rerun()
            except auth.AuthError as e:
                st.error(str(e))
    if len(storage.members_of_home(home_id)) > 1:
        st.caption("Evde başka üyeler var. Ev, üyeler ayrıldıktan sonra silinebilir.")
        return
    count = len(storage.load_house(home_id).devices)
    sure = st.checkbox(f"Evi ve {count} cihazını kalıcı olarak sil" if count else "Evi kalıcı olarak sil",
                       key=f"delete_sure_{home_id}")
    if st.button("Evi sil", icon=":material/delete:", width="stretch", disabled=not sure, key=f"delete_{home_id}"):
        try:
            auth.delete_home(storage, user["id"], home_id)
        except auth.AuthError as e:  # bu sırada eve biri katılmış olabilir
            st.error(str(e))
        else:
            _home_removed(user, home_id, f"{home['name']} silindi.")
