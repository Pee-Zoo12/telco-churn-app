import pandas as pd
import streamlit as st

from core import COLUMNS, load_meta, predict, risk_band
from validate import validate

MAX_ROWS = 500

st.title("Batch Check")
st.write(f"Upload a CSV of customers (up to {MAX_ROWS} rows) to score them all at once. "
         "The file is not saved.")

template = pd.DataFrame([{
    "tenure": 2, "Contract": "Month-to-month", "InternetService": "Fiber optic",
    "OnlineSecurity": "No", "TechSupport": "No", "PaymentMethod": "Electronic check",
    "PaperlessBilling": "Yes"}])
st.download_button("Download CSV template", template.to_csv(index=False),
                   "keepline_template.csv", "text/csv")

file = st.file_uploader("Upload CSV", type="csv")
if file is None:
    st.stop()

try:
    meta = load_meta()
    df = pd.read_csv(file)
except Exception:
    st.error("Sorry, that file could not be read. Please upload a valid CSV.")
    st.stop()

missing = [c for c in COLUMNS.values() if c not in df.columns]
if missing:
    st.error("Missing columns: " + ", ".join(missing))
    st.stop()
if len(df) > MAX_ROWS:
    st.error(f"Please upload at most {MAX_ROWS} rows.")
    st.stop()

df = df[list(COLUMNS.values())]
addons = ["OnlineSecurity", "TechSupport"]
df[addons] = df[addons].replace("No internet service", "No")

rows, problems = [], []
for number, row in df.iterrows():
    inputs = {key: (None if pd.isna(row[col]) else row[col]) for key, col in COLUMNS.items()}
    errors = validate(inputs)
    if errors:
        problems.append(f"Row {number + 2}: " + " ".join(errors))
        continue
    inputs["tenure"] = int(inputs["tenure"])
    try:
        prob, _ = predict(inputs, with_factors=False)
    except Exception:
        st.error("Sorry, the prediction model is not available right now.")
        st.stop()
    rows.append({**row.to_dict(), "Chance of leaving": round(prob, 3),
                 "Risk band": risk_band(prob, meta)})

if problems:
    with st.expander(f"{len(problems)} row(s) skipped"):
        for text in problems[:20]:
            st.write(text)

if not rows:
    st.warning("No valid rows to score.")
    st.stop()

result = pd.DataFrame(rows).sort_values("Chance of leaving", ascending=False)
bands = result["Risk band"].value_counts()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Scored", len(result))
c2.metric("High", int(bands.get("High", 0)))
c3.metric("Medium", int(bands.get("Medium", 0)))
c4.metric("Low", int(bands.get("Low", 0)))

st.dataframe(result, hide_index=True)
st.download_button("Download results (CSV)", result.to_csv(index=False),
                   "keepline_results.csv", "text/csv")
