"""Model training and evaluation for the CS 105 Telco Churn project (Jai's part).

Run from the project folder:   python src/train.py
The test set is used only in evaluate_model(), after every choice has been made
from the training data.
"""
import json
import platform
from pathlib import Path

import joblib
import matplotlib
import numpy as np
import pandas as pd
import sklearn
from scipy.stats import loguniform, randint
from sklearn.base import clone
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import (RandomizedSearchCV, StratifiedKFold, cross_val_predict,
                                     train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

if "ipykernel" not in __import__("sys").modules:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "docs" / "figures"
TABLE_DIR = ROOT / "docs" / "tables"
MODEL_DIR = ROOT / "models"
SEED = 42
THRESHOLD = 0.35
HIGH_FROM = 0.60
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

num_cols = ["tenure"]
cat_cols = ["Contract", "InternetService", "OnlineSecurity",
            "TechSupport", "PaymentMethod", "PaperlessBilling"]
FIELDS = num_cols + cat_cols


def load_data(path=None):
    """Read and clean the CSV, then make the stratified 80/20 split."""
    if path is None:
        found = sorted((ROOT / "data").glob("*Telco-Customer-Churn.csv"))
        if not found:
            raise SystemExit("Put Telco-Customer-Churn.csv inside the data/ folder.")
        path = found[0]
    df = pd.read_csv(path)
    if df.shape != (7043, 21):
        print(f"WARNING: expected 7043 rows x 21 columns, got {df.shape}")
    # 11 blank TotalCharges, all customers with tenure 0
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
    df = df.drop(columns="customerID")
    # internet service / phone service columns already record these
    df = df.replace({"No internet service": "No", "No phone service": "No"})
    y = df.pop("Churn").map({"No": 0, "Yes": 1})
    if y.isna().any():
        raise ValueError("Churn must contain only Yes or No")
    return train_test_split(df, y.astype(int), test_size=0.2, stratify=y, random_state=SEED)


def build_pipeline(model=None, numeric=None, categorical=None):
    """Preprocessing first, model last, in one object."""
    numeric = num_cols if numeric is None else numeric
    categorical = cat_cols if categorical is None else categorical
    # exactly as in the handoff guide; the selected columns have no missing values
    # (the only blanks, in TotalCharges, are filled in load_data)
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore", drop="if_binary"), categorical),
    ])
    if model is None:
        model = LogisticRegression(C=0.4, max_iter=5000)
    return Pipeline([("preprocess", preprocess), ("model", model)])


def cv_scores(estimator, X, y, threshold):
    """Per-fold ROC-AUC, macro F1, recall, precision, plus out-of-fold probabilities."""
    oof = np.zeros(len(y))
    rows = []
    for train_idx, val_idx in CV.split(X, y):
        fitted = clone(estimator).fit(X.iloc[train_idx], y.iloc[train_idx])
        p = fitted.predict_proba(X.iloc[val_idx])[:, 1]
        oof[val_idx] = p
        truth, pred = y.iloc[val_idx], (p >= threshold).astype(int)
        rows.append({"ROC-AUC": roc_auc_score(truth, p),
                     "Macro F1": f1_score(truth, pred, average="macro"),
                     "Churn recall": recall_score(truth, pred),
                     "Churn precision": precision_score(truth, pred, zero_division=0)})
    return pd.DataFrame(rows), oof


def save_table(table, name):
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(TABLE_DIR / f"{name}.csv", index=False)
    print(f"\n== {name} ==\n{table.to_string(index=False)}")
    return table


def save_figure(fig, name):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / f"{name}.png", dpi=160)
    plt.close(fig)


def compare_feature_sets(X_train, y_train):
    """T2: all fields against the seven fields (and tenure groups)."""
    all_num = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
    all_cat = [c for c in X_train.columns if c not in all_num]
    grouped = X_train.assign(tenure_group=pd.cut(
        X_train["tenure"], [-1, 6, 12, 24, 48, 72], labels=list("abcde")).astype(str))
    sets = [("All fields", X_train, all_num, all_cat),
            ("Seven fields", X_train, num_cols, cat_cols),
            ("Seven fields + tenure groups", grouped, num_cols, cat_cols + ["tenure_group"])]
    rows = []
    for label, X, numeric, categorical in sets:
        s, _ = cv_scores(build_pipeline(numeric=numeric, categorical=categorical),
                         X[numeric + categorical], y_train, THRESHOLD)
        rows.append({"Feature set": label, "Fields": len(numeric + categorical),
                     **{f"{k} mean": round(s[k].mean(), 3) for k in s},
                     "ROC-AUC std": round(s["ROC-AUC"].std(), 3)})
    return save_table(pd.DataFrame(rows), "T2_feature_sets")


def compare_imbalance(X_train, y_train):
    """T3: no adjustment, class weights, SMOTE inside folds, moved threshold."""
    X = X_train[FIELDS]
    options = [("None (threshold 0.50)", build_pipeline(), 0.50),
               ("Class weights (threshold 0.50)", build_pipeline(
                   LogisticRegression(C=0.4, max_iter=5000, class_weight="balanced")), 0.50),
               (f"Moved threshold ({THRESHOLD})", build_pipeline(), THRESHOLD)]
    try:
        from imblearn.over_sampling import SMOTE
        from imblearn.pipeline import Pipeline as ImbPipeline
        base = build_pipeline()
        smote = ImbPipeline([("preprocess", base[0]), ("smote", SMOTE(random_state=SEED)),
                             ("model", base[-1])])
        options.insert(2, ("SMOTE inside folds (threshold 0.50)", smote, 0.50))
    except ImportError:
        print("\nNOTE: imbalanced-learn is not installed, so the SMOTE row is missing.")
    rows = []
    for label, estimator, threshold in options:
        s, oof = cv_scores(estimator, X, y_train, threshold)
        rows.append({"Method": label,
                     **{k: round(s[k].mean(), 3) for k in s},
                     "Average predicted churn": round(oof.mean(), 3),
                     "Actual churn": round(y_train.mean(), 3)})
    return save_table(pd.DataFrame(rows), "T3_imbalance")


# name: (estimator, search space, number of random draws). Listed simplest first.
SEARCHES = {
    "Decision Tree": (DecisionTreeClassifier(random_state=SEED),
                      {"model__max_depth": randint(2, 11),
                       "model__min_samples_leaf": randint(1, 101)}, 40),
    "Logistic Regression": (LogisticRegression(max_iter=5000),
                            {"model__C": loguniform(0.01, 10)}, 40),
    "Random Forest": (RandomForestClassifier(random_state=SEED),
                      {"model__n_estimators": randint(100, 401),
                       "model__max_depth": randint(3, 13),
                       "model__min_samples_leaf": randint(1, 51),
                       "model__max_features": ["sqrt", 0.5, None]}, 30),
    "Gradient Boosting": (GradientBoostingClassifier(random_state=SEED),
                          {"model__n_estimators": randint(50, 301),
                           "model__learning_rate": loguniform(0.01, 0.2),
                           "model__max_depth": randint(1, 5),
                           "model__min_samples_leaf": randint(1, 51),
                           "model__subsample": [0.7, 0.85, 1.0]}, 30),
}


def describe(space):
    out = []
    for key, value in space.items():
        key = key.replace("model__", "")
        if isinstance(value, list):
            out.append(f"{key}: {value}")
            continue
        low, high = value.args[0], value.args[1]
        if value.dist.name == "randint":
            out.append(f"{key}: {low} to {high - 1}")
        else:
            out.append(f"{key}: {low} to {high} (log scale)")
    return "; ".join(out)


def compare_models(X_train, y_train):
    """T4, T5, F8: tune four algorithms and compare them on the same 5 folds."""
    X = X_train[FIELDS]
    tuned, scores, oofs, settings, rows = {}, {}, {}, [], []
    for name, (model, space, n_iter) in SEARCHES.items():
        search = RandomizedSearchCV(build_pipeline(model), space, n_iter=n_iter, cv=CV,
                                    scoring="roc_auc", random_state=SEED, n_jobs=-1,
                                    refit=True).fit(X, y_train)
        tuned[name] = search.best_estimator_
        best = {k.replace("model__", ""): (round(float(v), 4) if isinstance(v, float) else v)
                for k, v in search.best_params_.items()}
        settings.append({"Model": name, "Search ranges": describe(space),
                         "Random draws": n_iter, "Chosen values": str(
                             {k: (int(v) if isinstance(v, np.integer) else v)
                              for k, v in best.items()})})
        s, oofs[name] = cv_scores(tuned[name], X, y_train, THRESHOLD)
        scores[name] = s
        row = {"Model": name}
        for metric in s:
            row[f"{metric} mean"] = round(s[metric].mean(), 3)
            row[f"{metric} std"] = round(s[metric].std(), 3)
        rows.append(row)
    save_table(pd.DataFrame(settings), "T4_best_settings")
    table = save_table(pd.DataFrame(rows), "T5_model_comparison")

    metrics = ["ROC-AUC", "Macro F1", "Churn recall"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    labels = [n.replace(" ", "\n") for n in tuned]
    for ax, metric in zip(axes, metrics):
        ax.bar(labels, [scores[n][metric].mean() for n in tuned],
               yerr=[scores[n][metric].std() for n in tuned], capsize=5, color="#3b6ea8")
        ax.set_title(metric)
        ax.set_ylim(0, 1)
        ax.tick_params(axis="x", labelsize=8)
        for i, n in enumerate(tuned):
            ax.text(i, 0.05, f"{scores[n][metric].mean():.3f}", ha="center",
                    color="white", fontsize=9)
    fig.suptitle("5-fold cross-validation on training data (error bars: 1 std)")
    save_figure(fig, "F8_model_comparison")
    return tuned, table, scores, oofs


def choose_model(scores):
    """Which models are within one standard deviation of the best on both measures."""
    within = list(scores)
    for metric in ["ROC-AUC", "Macro F1"]:
        best = max(scores, key=lambda n: scores[n][metric].mean())
        floor = scores[best][metric].mean() - scores[best][metric].std()
        within = [n for n in within if scores[n][metric].mean() >= floor]
    print(f"\nWithin one std of the best on ROC-AUC and macro F1: {within}")
    if "Logistic Regression" not in within:
        print("WARNING: Logistic Regression is NOT within one std. Tell Pearly before "
              "using a different final model, and discuss this in the report.")
    return within


def threshold_outputs(y_train, oof):
    """F9, F10 and the risk band table, from out-of-fold predictions only."""
    grid = np.arange(0.05, 0.81, 0.01)
    recall = [recall_score(y_train, oof >= t) for t in grid]
    precision = [precision_score(y_train, oof >= t, zero_division=0) for t in grid]
    f1 = [f1_score(y_train, oof >= t, average="macro") for t in grid]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for values, label in [(precision, "Churn precision"), (recall, "Churn recall"),
                          (f1, "Macro F1")]:
        ax.plot(grid, values, label=label)
    ax.axvline(THRESHOLD, ls="--", color="gray", label=f"Chosen threshold {THRESHOLD}")
    ax.set(xlabel="Threshold", ylabel="Score", title="Threshold choice (out-of-fold)")
    ax.legend()
    save_figure(fig, "F9_threshold")

    actual, predicted = calibration_curve(y_train, oof, n_bins=10, strategy="quantile")
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.plot([0, 1], [0, 1], "--", color="gray", label="Perfect")
    ax.plot(predicted, actual, "o-", label="Logistic Regression")
    ax.set(xlabel="Average predicted probability", ylabel="Share that actually churned",
           title="Calibration (out-of-fold)", xlim=(0, 1), ylim=(0, 1))
    ax.legend()
    save_figure(fig, "F10_calibration")

    bands = []
    for label, low, high in [("Low", 0, THRESHOLD), ("Medium", THRESHOLD, HIGH_FROM),
                             ("High", HIGH_FROM, 1.01)]:
        mask = (oof >= low) & (oof < high)
        bands.append({"Band": label, "Share of customers": round(mask.mean(), 3),
                      "Churned": round(y_train[mask].mean(), 3)})
    save_table(pd.DataFrame(bands), "risk_bands")
    return {"recall": recall_score(y_train, oof >= THRESHOLD),
            "precision": precision_score(y_train, oof >= THRESHOLD),
            "mean_predicted": oof.mean(), "actual": y_train.mean(),
            "max_calibration_gap": np.abs(actual - predicted).max()}


def evaluate_model(pipeline, baseline, X_test, y_test):
    """T6, F11-F14. The only place the test set is used."""
    X = X_test[FIELDS]
    p = pipeline.predict_proba(X)[:, 1]
    pred = (p >= THRESHOLD).astype(int)
    metrics = {"ROC-AUC": roc_auc_score(y_test, p),
               "Macro F1": f1_score(y_test, pred, average="macro"),
               "Churn recall": recall_score(y_test, pred),
               "Churn precision": precision_score(y_test, pred),
               "Accuracy": accuracy_score(y_test, pred)}
    metrics = {k: round(float(v), 3) for k, v in metrics.items()}

    report = classification_report(y_test, pred, target_names=["Stayed", "Churned"],
                                   output_dict=True)
    rows = [{"Class": name, "Precision": round(report[name]["precision"], 3),
             "Recall": round(report[name]["recall"], 3),
             "F1": round(report[name]["f1-score"], 3), "Support": int(report[name]["support"])}
            for name in ["Stayed", "Churned", "macro avg"]]
    save_table(pd.DataFrame(rows), "T6_test_report")
    save_table(pd.DataFrame([metrics]), "T6_test_summary")

    matrix = confusion_matrix(y_test, pred)
    fig, ax = plt.subplots(figsize=(5, 4.5))
    ConfusionMatrixDisplay(matrix, display_labels=["Stayed", "Churned"]).plot(
        ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"Test set confusion matrix (threshold {THRESHOLD})")
    save_figure(fig, "F11_confusion_matrix")

    fig, ax = plt.subplots(figsize=(5.5, 5))
    for model, label in [(pipeline, "Logistic Regression"), (baseline, "Decision Tree baseline")]:
        probs = model.predict_proba(X)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, probs)
        ax.plot(fpr, tpr, label=f"{label} (AUC {roc_auc_score(y_test, probs):.3f})")
    ax.plot([0, 1], [0, 1], "--", color="gray", label="Chance")
    ax.set(xlabel="False positive rate", ylabel="True positive rate", title="Test set ROC curve")
    ax.legend(loc="lower right")
    save_figure(fig, "F12_roc_curve")

    result = permutation_importance(pipeline, X, y_test, scoring="roc_auc",
                                    n_repeats=30, random_state=SEED)
    order = np.argsort(result.importances_mean)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(np.array(FIELDS)[order], result.importances_mean[order],
            xerr=result.importances_std[order], color="#3b6ea8")
    ax.set(xlabel="Drop in ROC-AUC when shuffled", title="Permutation importance (test set)")
    save_figure(fig, "F13_permutation_importance")

    names = [n.split("__", 1)[1] for n in pipeline[:-1].get_feature_names_out()]
    coefs = pd.Series(pipeline[-1].coef_[0], index=names).sort_values()
    fig, ax = plt.subplots(figsize=(8.5, 6))
    ax.barh(coefs.index, coefs.values,
            color=["#c0504d" if c > 0 else "#3b6ea8" for c in coefs])
    ax.axvline(0, color="black", lw=0.8)
    ax.set(xlabel="Coefficient (right raises churn risk, left lowers it)",
           title="Logistic Regression coefficients")
    save_figure(fig, "F14_coefficients")

    importance = [FIELDS[i] for i in order[::-1]]
    return metrics, matrix, importance, coefs


def save_model(pipeline, X_train, metrics):
    """Write the two handoff files with the names Pearly's app expects."""
    MODEL_DIR.mkdir(exist_ok=True)
    X_t = pipeline[:-1].transform(X_train[FIELDS])
    if hasattr(X_t, "toarray"):
        X_t = X_t.toarray()
    feature_means = X_t.mean(axis=0).tolist()
    meta = {
        "model_name": "Logistic Regression",
        "threshold": THRESHOLD,
        "bands": {"medium_from": THRESHOLD, "high_from": HIGH_FROM},
        "fields": FIELDS,
        "test_metrics": metrics,
        "library_versions": {
            "python": platform.python_version(), "scikit-learn": sklearn.__version__,
            "pandas": pd.__version__, "numpy": np.__version__, "joblib": joblib.__version__,
        },
        "feature_means": feature_means,
    }
    joblib.dump(pipeline, MODEL_DIR / "churn_pipeline.joblib")
    (MODEL_DIR / "metadata.json").write_text(json.dumps(meta, indent=2))
    return meta


def main(path=None):
    X_train, X_test, y_train, y_test = load_data(path)
    print(f"Train {len(X_train)} rows, test {len(X_test)} rows, "
          f"training churn rate {y_train.mean():.3f}")
    compare_feature_sets(X_train, y_train)
    compare_imbalance(X_train, y_train)
    tuned, table, scores, oofs = compare_models(X_train, y_train)
    within = choose_model(scores)
    oof_info = threshold_outputs(y_train, oofs["Logistic Regression"])
    pipeline = tuned["Logistic Regression"]  # already refitted on the full training set
    metrics, matrix, importance, coefs = evaluate_model(
        pipeline, tuned["Decision Tree"], X_test, y_test)
    save_model(pipeline, X_train, metrics)
    from report import write_documents
    write_documents(ROOT, table, within, pipeline[-1].C, oof_info, metrics, matrix,
                    importance, coefs)
    print("\nDone. Now run:  python src/check_handoff.py")


if __name__ == "__main__":
    main()
