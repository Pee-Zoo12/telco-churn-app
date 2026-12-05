LABELS = {
    "tenure": "Tenure", "Contract": "Contract", "InternetService": "Internet service",
    "OnlineSecurity": "Online security", "TechSupport": "Tech support",
    "PaymentMethod": "Payment method", "PaperlessBilling": "Paperless billing",
}


def top_factors(pipeline, meta, row):
    """Top 3 fields for one customer: coefficient x (value - training average),
    added up per original field and shown with the customer's own value."""
    preprocess = pipeline[:-1]
    model = pipeline[-1]

    x = preprocess.transform(row)
    if hasattr(x, "toarray"):
        x = x.toarray()
    contributions = model.coef_[0] * (x[0] - meta["feature_means"])
    names = preprocess.get_feature_names_out()

    totals = {}
    for name, value in zip(names, contributions):
        name = name.split("__", 1)[-1]
        field = next(f for f in LABELS if name == f or name.startswith(f + "_"))
        totals[field] = totals.get(field, 0) + value

    top3 = sorted(totals.items(), key=lambda t: abs(t[1]), reverse=True)[:3]
    result = []
    for field, value in top3:
        shown = row[field].iloc[0]
        if field == "tenure":
            shown = f"{shown} months"
        result.append((f"{LABELS[field]}: {shown}", float(value)))
    return result
