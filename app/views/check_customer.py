import streamlit as st

import db
from core import load_meta, predict, risk_band, BAND_COLORS, BAND_ACTIONS
from validate import CONTRACTS, INTERNET, YES_NO, PAYMENTS, validate

st.title("Check a Customer")
st.write("Enter the customer's details to see how likely they are to leave.")

try:
    meta = load_meta()
except Exception:
    st.error("Sorry, the app settings could not be loaded. Please try again later.")
    st.stop()

with st.container(border=True):
    left, right = st.columns(2)
    with left:
        tenure = st.number_input("Tenure (months)", step=1, value=None, placeholder="0 to 72")
        contract = st.selectbox("Contract", CONTRACTS, index=None, placeholder="Choose one")
        internet = st.selectbox("Internet service", INTERNET, index=None, placeholder="Choose one")
        payment = st.selectbox("Payment method", PAYMENTS, index=None, placeholder="Choose one")
    no_internet = internet == "No"
    with right:
        security = st.selectbox("Online security", YES_NO, index=None,
                                placeholder="Choose one", disabled=no_internet)
        support = st.selectbox("Tech support", YES_NO, index=None,
                               placeholder="Choose one", disabled=no_internet)
        paperless = st.selectbox("Paperless billing", YES_NO, index=None, placeholder="Choose one")
        if no_internet:
            security = support = "No"
            st.caption("Security and support are set to No (no internet service).")
    check = st.button("Check customer")

if check:
    inputs = {"tenure": tenure, "contract": contract, "internet": internet,
              "security": security, "support": support,
              "payment": payment, "paperless": paperless}
    errors = validate(inputs)
    if errors:
        for message in errors:
            st.error(message)
        st.stop()

    try:
        prob, factors = predict(inputs)
    except FileNotFoundError:
        st.error("Sorry, the prediction model is not available right now. Please try again later.")
        st.stop()
    except Exception:
        st.error("Sorry, something went wrong. Please check the entries and try again.")
        st.stop()

    band = risk_band(prob, meta)
    st.markdown(
        f"<div class='result' style='border-color:{BAND_COLORS[band]}'>"
        f"<div class='pct'>{prob:.0%}</div>"
        f"<div class='band' style='color:{BAND_COLORS[band]}'>{band} risk</div>"
        f"<div>{BAND_ACTIONS[band]}</div></div>", unsafe_allow_html=True)

    st.write("")
    st.write("**Main reasons**")
    for label, effect in factors:
        st.write(f"- {label} ({'raises' if effect > 0 else 'lowers'} risk)")

    if contract in ("One year", "Two year"):
        st.info("Careful: the model misses most churners on long contracts, "
                "so a low score here is not a guarantee.")

    try:
        db.add_check(st.session_state["user"]["username"], prob, band)
    except Exception:
        st.warning("The result could not be saved to the history.")
