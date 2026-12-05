"""Section 7 of the handoff guide. Run in a new process: python src/check_handoff.py"""
import json
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
p = joblib.load(ROOT / "models" / "churn_pipeline.joblib")
meta = json.loads((ROOT / "models" / "metadata.json").read_text())

values = [
    [2, "Month-to-month", "Fiber optic", "No", "No", "Electronic check", "Yes"],
    [60, "Two year", "DSL", "Yes", "Yes", "Credit card (automatic)", "No"],
    [12, "Month-to-month", "DSL", "No", "No", "Mailed check", "Yes"],
]
cases = pd.DataFrame(values, columns=meta["fields"])
probs = p.predict_proba(cases)[:, 1]
ok = True
for name, got, expected in zip("ABC", probs, [0.76, 0.01, 0.39]):
    close = abs(got - expected) <= 0.05
    ok &= close
    print(f"Case {name}: {got:.3f} (expected about {expected}) {'OK' if close else 'CHECK'}")
n_names = len(p[:-1].get_feature_names_out())
same = n_names == len(meta["feature_means"])
coef = hasattr(p[-1], "coef_")
print(f"Features {n_names}, feature_means {len(meta['feature_means'])}: {'OK' if same else 'FAIL'}")
print(f"Last step has coef_: {coef}")
print("scikit-learn version to send Pearly:", meta["library_versions"]["scikit-learn"])
print("ALL CHECKS PASSED" if ok and same and coef else "SOMETHING NEEDS CHECKING")
