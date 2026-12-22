"""Giriş, kayıt ve ev seçimi ekranları (Issue #27).

Hesap ve ev işlemlerinin kendisi core/auth.py'dedir; bu dosya yalnızca ekranları çizer.
"""

import streamlit as st

from core import auth
from core.demo import DEMO_MEMBER, DEMO_OWNER, DEMO_PASSWORD
from ui import LOGIN_CSS, account_html, brand_html, form_head_html, login_hero_html, members_html

ROLE_NAMES = {"owner": "sahip", "member": "üye"}


def _start_session(user, home_id=None):
    """Önceki oturumdan kalan her şeyi temizleyip kullanıcıyı içeri alır."""
    for key in list(st.session_state):
        del st.session_state[key]
    st.session_state.user = user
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
        if st.form_submit_button("Eve katıl", width="stretch", key=f"join_submit_{key}"):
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
    homes = storage.homes_of_user(user["id"])
    if not homes:
        _home_setup_screen(storage, user)
        st.stop()
    if st.session_state.get("home_id") not in {h["id"] for h in homes}:
        st.session_state.home_id = homes[0]["id"]
    return user, homes


def account_sidebar(storage, user, homes):
    """Kenar çubuğundaki hesap bölümü: ev seçimi, ev kodu, üyeler, çıkış."""
    home_id = st.session_state.home_id
    home = next(h for h in homes if h["id"] == home_id)
    st.markdown(account_html(user["username"], home["name"], ROLE_NAMES[home["role"]]), unsafe_allow_html=True)
    if len(homes) > 1:
        ids = [h["id"] for h in homes]
        names = {h["id"]: h["name"] for h in homes}
        picked = st.selectbox("Ev", ids, index=ids.index(home_id), format_func=names.get, key="home_pick")
        if picked != home_id:
            _start_session(user, picked)
            st.rerun()
    members = storage.members_of_home(home_id)
    st.markdown(members_html([(m["username"], ROLE_NAMES[m["role"]]) for m in members]), unsafe_allow_html=True)
    st.markdown('<div class="fh-side-lab">Davet kodu</div>', unsafe_allow_html=True)
    st.code(home["invite_code"], language=None)
    st.caption("Bu kodu paylaşarak ev halkını bu eve davet edin.")
    with st.popover("Başka ev", icon=":material/add_home:", width="stretch"):
        join_tab, new_tab = st.tabs(["Eve katıl", "Yeni ev kur"])
        with join_tab:
            _join_form(storage, user, "side")
        with new_tab:
            _create_form(storage, user, "side")
    if st.button("Çıkış yap", icon=":material/logout:", width="stretch", key="logout"):
        logout()
