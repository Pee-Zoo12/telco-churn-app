import pandas as pd
import streamlit as st

import db
from core import load_meta, BAND_ACTIONS

user = st.session_state["user"]
is_admin = user["role"] == "Administrator"
checks = db.get_checks(None if is_admin else user["username"])

st.title(f"Welcome, {user['name']}")
st.write("Find out which customers are most likely to leave, and who to contact first.")

c1, c2, c3 = st.columns(3)
c1.metric("Checks made", len(checks))
c2.metric("High-risk customers", int((checks["Risk band"] == "High").sum()))
c3.metric("Average risk", f"{checks['Chance of leaving'].mean() if len(checks) else 0:.0%}")
st.caption("Showing everyone's checks." if is_admin else "Showing your own checks.")

st.subheader("Risk bands")
try:
    meta = load_meta()
    medium, high_from = meta["bands"]["medium_from"], meta["bands"]["high_from"]
    st.table(pd.DataFrame({
        "Band": ["Low", "Medium", "High"],
        "Chance of leaving": [f"Below {medium:.0%}", f"{medium:.0%} to below {high_from:.0%}",
                              f"{high_from:.0%} and above"],
        "Suggested action": [BAND_ACTIONS["Low"], BAND_ACTIONS["Medium"], BAND_ACTIONS["High"]],
    }).set_index("Band"))
except Exception:
    st.error("Sorry, the app settings could not be loaded.")

if len(checks):
    st.subheader("Checks by risk band")
    for band in ["Low", "Medium", "High"]:
        count = int((checks["Risk band"] == band).sum())
        st.progress(count / len(checks), text=f"{band}: {count}")
