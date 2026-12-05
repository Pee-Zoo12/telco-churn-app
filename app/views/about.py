import pandas as pd
import streamlit as st

from config import APP_NAME, TEAM, FIGURES_DIR
from core import load_meta

st.title("About the Model")

try:
    meta = load_meta()
except Exception:
    st.error("Sorry, the model details could not be loaded.")
    st.stop()

with st.container(border=True):
    st.write(f"**Algorithm:** {meta['model_name']}")
    st.write("**Dataset:** Telco Customer Churn (IBM sample data, via Kaggle), "
             "7,043 customers. Fictional company.")
    st.write(f"**Alert threshold:** {meta['threshold']}")

st.subheader("Test performance")
metrics = pd.DataFrame({
    "Metric": list(meta["test_metrics"].keys()),
    "Value": ["pending" if v is None else str(v) for v in meta["test_metrics"].values()],
}).set_index("Metric")
st.table(metrics)

for path in sorted(FIGURES_DIR.glob("F1[1-4]*.png")):
    st.image(str(path))

st.subheader("Limitations")
st.write("- Screening aid only. It does not say when a customer will leave.")
st.write("- Weak on long contracts: most churners there are missed.")
st.write("- Seniors are flagged more often, and they also churn more.")
st.write("- Customer details are never stored. History keeps only the time, user, "
         "risk band and score of each check.")

st.caption(f"{APP_NAME} was built by {', '.join(TEAM)} for CS 105.")
