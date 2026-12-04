# Model results and interpretations

## Choice of model
Logistic Regression (C = 1.57) is within one standard deviation of the best model on both ROC-AUC and macro F1. Its ROC-AUC is 0.842 +/- 0.013; the highest of the four is Gradient Boosting at 0.847 +/- 0.013. It was chosen because each prediction can be explained from its coefficients. Note: the Decision Tree is also within one standard deviation and is arguably as simple. Logistic Regression is preferred because it gives smooth probabilities for the risk bands and per-customer explanations. Say this openly if asked.

## Threshold
The threshold 0.35 was fixed in the project plan from an earlier design check on training data.
On out-of-fold predictions in this run it catches 71.2% of churners with
56.4% precision.

## Figure notes
- F8: compares the four tuned models; overlapping error bars mean small gaps are not meaningful.
- F9: lowering the threshold catches more churners but raises false alarms.
- F10: average predicted churn is 26.5% against 26.5% actual;
  the largest gap in any tenth of customers is 5.5%.
- F11: of 374 churners in the test set, 265 were caught and 109 missed;
  there were 220 false alarms and 815 correct "stayed" results.
- F12: the final model's test ROC-AUC is 0.836; the curve compares it with the tree baseline.
- F13: shuffling InternetService hurts ROC-AUC most, followed by tenure and Contract.
- F14: largest positive coefficients: InternetService_Fiber optic, PaperlessBilling_Yes, Contract_Month-to-month. Largest negative: InternetService_No, Contract_Two year, tenure.
  These are associations, not causes.

## Test results (threshold 0.35)
- ROC-AUC: 0.836
- Macro F1: 0.725
- Churn recall: 0.709
- Churn precision: 0.546
- Accuracy: 0.767

## Success targets
- Macro F1: 0.725 (target 0.70) - met
- ROC-AUC: 0.836 (target 0.80) - met
- Churn recall: 0.709 (target 0.70) - met

## Limitations to state
- Tuning and model comparison used the same 5 folds, so cross-validation scores are slightly optimistic.
- The data is IBM sample data about a fictional company.
- The model does not say when a customer will leave or whether an offer will keep them.
