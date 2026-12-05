import json

import joblib
import pandas as pd
import streamlit as st


from config import MODEL_PATH, META_PATH
from explain import top_factors


COLUMNS = {
    "tenure": "tenure", "contract": "Contract", "internet": "InternetService",
    "security": "OnlineSecurity", "support": "TechSupport",
    "payment": "PaymentMethod", "paperless": "PaperlessBilling",
}

BAND_COLORS = {"Low": "#5B8C5A", "Medium": "#D39B2A", "High": "#B03A2E"}
BAND_ACTIONS = {"Low": "Routine service.", "Medium": "Check in with the customer.",
                "High": "Contact this customer first."}


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def load_meta():
    with open(META_PATH) as f:
        return json.load(f)


def predict(inputs, with_factors=True):
    """Return (probability, top factors). Factors are [] when not requested."""
    
    pipeline = load_model()
    row = pd.DataFrame([{COLUMNS[k]: v for k, v in inputs.items()}])
    prob = float(pipeline.predict_proba(row)[0, 1])
    factors = top_factors(pipeline, load_meta(), row) if with_factors else []
    return prob, factors


def risk_band(prob, meta):
    if prob >= meta["bands"]["high_from"]:
        return "High"
    if prob >= meta["bands"]["medium_from"]:
        return "Medium"
    return "Low"
