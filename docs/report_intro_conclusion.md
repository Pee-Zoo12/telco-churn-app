Video parts 1 and 6 - Mio (target 1:30 each)

 Introduction

Customer churn happens when customers stop using a company's service. For a telecom company, each lost customer means lost income. Since staff cannot contact everyone, they need a way to decide whom to contact first and what to talk about.

This project is intended for retention and customer service staff who may have no machine learning background. It treats churn prediction as a supervised binary classification task, where the target is Churn (Yes = 1). It uses the Telco Customer Churn dataset, which is IBM sample data about a fictional company with 7,043 customers.

The objectives are to compare four algorithms (Decision Tree, Logistic Regression, Random Forest and Gradient Boosting), choose one using cross-validation, and deploy it in a web application that explains its predictions. The system is a screening aid. It does not predict when a customer will leave or prove that an offer will keep them.

Conclusion and Recommendations

The project compared four algorithms and deployed Logistic Regression in a web application. Its validation ROC-AUC (0.842) was within one standard deviation of the highest score, from Gradient Boosting (0.847), and its predictions can be explained through its coefficients. On the test set, it achieved a ROC-AUC of 0.836, a macro F1 of 0.725 and a churn recall of 0.709, meeting all three targets. Churn precision was 0.546, so many flagged customers did not actually leave.

The system has limitations. Tuning and comparison used the same five folds, so cross-validation scores are slightly optimistic. The data describes a fictional company. The model misses most churners on long contracts, and it flags senior customers more often, although they also churn more.

We recommend testing the model on real company data before actual use, monitoring its errors across customer groups, and retraining it as customer behavior changes. Staff should treat each result as a guide for follow-up and apply their own judgment.
