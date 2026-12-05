CONTRACTS = ["Month-to-month", "One year", "Two year"]
INTERNET = ["DSL", "Fiber optic", "No"]
YES_NO = ["Yes", "No"]
PAYMENTS = ["Electronic check", "Mailed check",
            "Bank transfer (automatic)", "Credit card (automatic)"]

# key -> (label, allowed options)
CHOICES = {
    "contract": ("Contract", CONTRACTS),
    "internet": ("Internet service", INTERNET),
    "security": ("Online security", YES_NO),
    "support": ("Tech support", YES_NO),
    "payment": ("Payment method", PAYMENTS),
    "paperless": ("Paperless billing", YES_NO),
}


def validate(data):
    """Return a list of messages. An empty list means the input is fine."""
    errors = []

    tenure = data.get("tenure")
    if tenure is None:
        errors.append("Tenure: please enter the number of months.")
    elif tenure != int(tenure) or not 0 <= tenure <= 72:
        errors.append("Tenure: enter a whole number from 0 to 72.")

    for key, (label, options) in CHOICES.items():
        if data.get(key) not in options:
            errors.append(f"{label}: please choose an option.")

    if data.get("internet") == "No":
        if data.get("security") != "No" or data.get("support") != "No":
            errors.append("Online security and tech support must be No "
                          "when there is no internet service.")
    return errors
