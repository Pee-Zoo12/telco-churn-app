from datetime import date

import streamlit as st

from auth import check_login, logout
from config import APP_NAME, TAGLINE, LOGO_PATH
from style import load_css, load_login_css, header, logo_tag

st.set_page_config(page_title=APP_NAME, page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "☕")
load_css()


def show_login():
    load_login_css()
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        st.markdown(f"<div class='login-head'>{logo_tag()}"
                    f"<div class='login-name'>{APP_NAME}</div>"
                    f"<div class='login-tag'>{TAGLINE}</div></div>", unsafe_allow_html=True)
        with st.form("login"):
            st.write("**Sign in to continue**")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)
        if submitted:
            user = check_login(username, password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            st.error("Wrong username or password.")
        st.markdown("<div class='login-note'>Demo accounts: staff / staff2026 "
                    "or admin / keepline2026</div>", unsafe_allow_html=True)


if "user" not in st.session_state:
    show_login()
    st.stop()

header(st.session_state["user"], date.today().strftime("%B %d, %Y"))

pages = [
    st.Page("views/dashboard.py", title="Dashboard", icon=":material/dashboard:"),
    st.Page("views/check_customer.py", title="Check Customer", icon=":material/person_search:"),
    st.Page("views/batch.py", title="Batch Check", icon=":material/upload_file:"),
    st.Page("views/history.py", title="History", icon=":material/history:"),
    st.Page("views/about.py", title="About the Model", icon=":material/info:"),
]
page = st.navigation(pages)

if st.sidebar.button("Log out", use_container_width=True):
    logout()
    st.rerun()

page.run()
