import streamlit as st

import db

user = st.session_state["user"]
is_admin = user["role"] == "Administrator"
owner = None if is_admin else user["username"]

st.title("History")
st.write("Only the time, user, risk band and score are saved, never the customer's details. "
         + ("You see everyone's checks." if is_admin else "You see your own checks."))

checks = db.get_checks(owner)
if checks.empty:
    st.info("No checks yet. Use Check Customer to get started.")
    st.stop()

table = checks if is_admin else checks.drop(columns="User")
st.dataframe(table, hide_index=True,
             column_config={"Chance of leaving": st.column_config.ProgressColumn(
                 "Chance of leaving", min_value=0.0, max_value=1.0, format="percent")})

left, right = st.columns(2)
left.download_button("Download history (CSV)", table.to_csv(index=False),
                     "keepline_history.csv", "text/csv")
if right.button("Clear history"):
    db.clear_checks(owner)
    st.rerun()
