import base64

import streamlit as st

from config import APP_NAME, TAGLINE, LOGO_PATH

CSS = """
<style>
.stApp { background: #FBF3E6; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.5rem; max-width: 1100px; }

/* sidebar */
[data-testid="stSidebar"] { background: #3B2410; }
[data-testid="stSidebar"] * { color: #F5E4D6; }
[data-testid="stSidebarNavLink"] { border-radius: 6px; }
[data-testid="stSidebarNavLink"]:hover { background: #5A3A0E; }
[data-testid="stSidebarNavLink"][aria-current="page"] { background: #8B5530; }

/* buttons */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    background: #5A3A0E; border: 0; border-radius: 6px; }
.stButton > button p, .stFormSubmitButton > button p, .stDownloadButton > button p {
    color: #F5E4D6 !important; font-weight: 600; }
.stButton > button:hover, .stFormSubmitButton > button:hover,
.stDownloadButton > button:hover { background: #8B5530; }
[data-testid="stSidebar"] .stButton > button { background: #D4AD76; }
[data-testid="stSidebar"] .stButton > button p { color: #3B2410 !important; }

/* cards */
[data-testid="stMetric"] { background: #D4AD76; padding: 14px 18px; border-radius: 8px; }
[data-testid="stMetric"] * { color: #3B2410; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #FFFFFF; border-color: #E3CFAE; }

.topbar { background: #D4AD76; border-radius: 10px; padding: 12px 20px;
          display: flex; justify-content: space-between; align-items: center;
          margin-bottom: 18px; }
.brand { display: flex; align-items: center; gap: 14px; }
.brand img { width: 56px; height: 56px; }
.brand-name { font-family: Georgia, serif; font-size: 28px; font-weight: bold; color: #3B2410; }
.brand-tag { font-size: 13px; color: #5A3A0E; }
.who { text-align: right; font-size: 13px; color: #3B2410; }

.result { background: #FFFFFF; border-left: 8px solid; border-radius: 8px; padding: 16px 20px; }
.result .pct { font-size: 40px; font-weight: bold; color: #3B2410; }
.result .band { font-size: 18px; font-weight: bold; }

@media (max-width: 640px) {
    .topbar { flex-direction: column; align-items: flex-start; gap: 8px; }
    .who { text-align: left; }
    .brand-name { font-size: 22px; }
}
</style>
"""

LOGIN_CSS = """
<style>
.stApp { background: #3B2410; }
[data-testid="stSidebar"] { display: none; }
[data-testid="stVerticalBlockBorderWrapper"] { background: transparent; border-color: transparent; }
[data-testid="stForm"] { background: #583810; border: 0; border-radius: 10px; }
[data-testid="stWidgetLabel"] p, [data-testid="stForm"] p { color: #F5E4D6; font-weight: 600; }
[data-testid="stAlert"] { background: #F5E4D6; }
[data-testid="stAlert"] p { color: #7A1F16; }
.login-head { text-align: center; }
.login-head img { width: 110px; }
.login-name { font-family: Georgia, serif; font-size: 36px; font-weight: bold; color: #D4AD76; }
.login-tag { color: #F5E4D6; margin-bottom: 16px; }
.login-note { color: #D4AD76; font-size: 13px; text-align: center; }
</style>
"""


def logo_tag(css_class=""):
    """The logo as an <img> tag, or a coffee emoji if the file is missing."""
    if not LOGO_PATH.exists():
        return "<span style='font-size:40px'>&#9749;</span>"
    data = base64.b64encode(LOGO_PATH.read_bytes()).decode()
    return f"<img src='data:image/png;base64,{data}' class='{css_class}'>"


def load_css():
    st.markdown(CSS, unsafe_allow_html=True)


def load_login_css():
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)


def header(user, today):
    st.markdown(
        f"<div class='topbar'><div class='brand'>{logo_tag()}"
        f"<div><div class='brand-name'>{APP_NAME}</div>"
        f"<div class='brand-tag'>{TAGLINE}</div></div></div>"
        f"<div class='who'><b>{user['name']}</b><br>{user['role']}<br>{today}</div></div>",
        unsafe_allow_html=True)
