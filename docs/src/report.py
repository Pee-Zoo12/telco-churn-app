"""Writes the written justification and video script using the numbers of this run."""


def write_documents(root, table, within, best_c, oof, metrics, matrix, importance, coefs):
    rows = table.set_index("Model")
    lr = rows.loc["Logistic Regression"]
    best_name = rows["ROC-AUC mean"].idxmax()
    best = rows.loc[best_name]
    tn, fp, fn, tp = matrix.ravel()
    up = ", ".join(coefs[coefs > 0].sort_values(ascending=False).index[:3])
    down = ", ".join(coefs[coefs < 0].sort_values().index[:3])
    others = [n for n in within if n != "Logistic Regression"]

    if "Logistic Regression" in within:
        choice = (f"Logistic Regression (C = {best_c:.3g}) is within one standard deviation "
                  f"of the best model on both ROC-AUC and macro F1. Its ROC-AUC is "
                  f"{lr['ROC-AUC mean']:.3f} +/- {lr['ROC-AUC std']:.3f}; the highest of the four is "
                  f"{best_name} at {best['ROC-AUC mean']:.3f} +/- {best['ROC-AUC std']:.3f}. "
                  "It was chosen because each prediction can be explained from its "
                  "coefficients.")
        if "Decision Tree" in others:
            choice += (" Note: the Decision Tree is also within one standard deviation and is "
                       "arguably as simple. Logistic Regression is preferred because it gives "
                       "smooth probabilities for the risk bands and per-customer explanations. "
                       "Say this openly if asked.")
    else:
        choice = ("WARNING: Logistic Regression was NOT within one standard deviation in this "
                  "run. The plan's selection rule does not support it. Discuss with the group.")

    targets = [("Macro F1", 0.70), ("ROC-AUC", 0.80), ("Churn recall", 0.70)]
    target_lines = "\n".join(
        f"- {name}: {metrics[name]:.3f} (target {goal:.2f}) - "
        f"{'met' if metrics[name] >= goal else 'NOT met, report it and do not retune'}"
        for name, goal in targets)

    summary = f"""# Model results and interpretations

## Choice of model
{choice}

## Threshold
The threshold 0.35 was fixed in the project plan from an earlier design check on training data.
On out-of-fold predictions in this run it catches {oof['recall']:.1%} of churners with
{oof['precision']:.1%} precision.

## Figure notes
- F8: compares the four tuned models; overlapping error bars mean small gaps are not meaningful.
- F9: lowering the threshold catches more churners but raises false alarms.
- F10: average predicted churn is {oof['mean_predicted']:.1%} against {oof['actual']:.1%} actual;
  the largest gap in any tenth of customers is {oof['max_calibration_gap']:.1%}.
- F11: of {tp + fn} churners in the test set, {tp} were caught and {fn} missed;
  there were {fp} false alarms and {tn} correct "stayed" results.
- F12: the final model's test ROC-AUC is {metrics['ROC-AUC']:.3f}; the curve compares it with the tree baseline.
- F13: shuffling {importance[0]} hurts ROC-AUC most, followed by {importance[1]} and {importance[2]}.
- F14: largest positive coefficients: {up}. Largest negative: {down}.
  These are associations, not causes.

## Test results (threshold 0.35)
{chr(10).join(f'- {k}: {v:.3f}' for k, v in metrics.items())}

## Success targets
{target_lines}

## Limitations to state
- Tuning and model comparison used the same 5 folds, so cross-validation scores are slightly optimistic.
- The data is IBM sample data about a fictional company.
- The model does not say when a customer will leave or whether an offer will keep them.
"""

    if "Logistic Regression" not in within:
        closing = "[REVISE: selection rule not met]"
    else:
        lead = ("That was the highest" if best_name == "Logistic Regression"
                else "The gap is within one standard deviation")
        closing = (f"{lead}, so we chose Logistic Regression, which we can explain "
                   "customer by customer.")

    script = f"""# Video part 4 - Jai (target 3:00). File name: 04_Jai_models.mp4

**[0:00-0:35] Show T5**
"I'm Jai, and I handled modeling. We compared four algorithms: a Decision Tree as our
baseline, Logistic Regression, Random Forest and Gradient Boosting. Each was tuned with
randomized search and checked with stratified five-fold cross-validation, using only the
80 percent training data. We locked the other 20 percent away for one final test.
We use seven inputs that staff can easily look up: tenure, contract, internet service, online
security, tech support, payment method and paperless billing. In validation, seven fields
performed almost as well as all of them."

**[0:35-1:15] Still on T5**
"Logistic Regression had a validation ROC-AUC of {lr['ROC-AUC mean']:.3f}. The highest was
{best_name} at {best['ROC-AUC mean']:.3f}. {closing} We compared models mainly on ROC-AUC, which measures how well a model ranks
customers who leave above customers who stay, and on macro F1, which gives both groups equal
weight. All four models were close, so a more complex model would have added little."

**[1:15-1:45] Show F9**
"Only about a quarter of customers churn, so a cutoff of 0.5 misses many of them. We lowered
it to 0.35. In validation that caught {oof['recall']:.0%} of churners. The cost is more false
alarms. We preferred this to class weights, because class
weights push the predicted probabilities well above the real churn rate. Without them, the
percentage shown in the app stays close to what we observed. In the app, below 35 percent is
low risk, 35 to 60 is medium, and 60 and above is high."

**[1:45-2:30] Show T6 and F11, then F12**
"We used the locked test set only for the final evaluation. ROC-AUC was {metrics['ROC-AUC']:.3f},
macro F1 {metrics['Macro F1']:.3f}, churn recall {metrics['Churn recall']:.3f} and precision
{metrics['Churn precision']:.3f}. Out of {tp + fn} customers who left, we caught {tp} and missed {fn}. There were also {fp}
false alarms, so this is a tool for deciding whom to check on first, not a verdict about a
customer."

**[2:30-3:00] Show F13**
"The most important input was {importance[0]}, then {importance[1]} and {importance[2]}.
These show association, not cause. For example, we cannot claim that changing a
customer's internet service would keep them. The preprocessing and model are saved as one file,
so the app applies exactly the same steps. Next, Pearly will show the app."
"""
    (root / "docs" / "model_results.md").write_text(summary)
    (root / "docs" / "video_script_jai.md").write_text(script)
