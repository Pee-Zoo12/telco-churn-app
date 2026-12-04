# Video part 4 - Jai (target 3:00). File name: 04_Jai_models.mp4

**[0:00-0:35] Show T5**
"I'm Jai, and I handled modeling. We compared four algorithms: a Decision Tree as our
baseline, Logistic Regression, Random Forest and Gradient Boosting. Each was tuned with
randomized search and checked with stratified five-fold cross-validation, using only the
80 percent training data. We locked the other 20 percent away for one final test.
We use seven inputs that staff can easily look up: tenure, contract, internet service, online
security, tech support, payment method and paperless billing. In validation, seven fields
performed almost as well as all of them."

**[0:35-1:15] Still on T5**
"Logistic Regression had a validation ROC-AUC of 0.842. The highest was
Gradient Boosting at 0.847. The gap is within one standard deviation, so we chose Logistic Regression, which we can explain customer by customer. We compared models mainly on ROC-AUC, which measures how well a model ranks
customers who leave above customers who stay, and on macro F1, which gives both groups equal
weight. All four models were close, so a more complex model would have added little."

**[1:15-1:45] Show F9**
"Only about a quarter of customers churn, so a cutoff of 0.5 misses many of them. We lowered
it to 0.35. In validation that caught 71% of churners. The cost is more false
alarms. We preferred this to class weights, because class
weights push the predicted probabilities well above the real churn rate. Without them, the
percentage shown in the app stays close to what we observed. In the app, below 35 percent is
low risk, 35 to 60 is medium, and 60 and above is high."

**[1:45-2:30] Show T6 and F11, then F12**
"We used the locked test set only for the final evaluation. ROC-AUC was 0.836,
macro F1 0.725, churn recall 0.709 and precision
0.546. Out of 374 customers who left, we caught 265 and missed 109. There were also 220
false alarms, so this is a tool for deciding whom to check on first, not a verdict about a
customer."

**[2:30-3:00] Show F13**
"The most important input was InternetService, then tenure and Contract.
These show association, not cause. For example, we cannot claim that changing a
customer's internet service would keep them. The preprocessing and model are saved as one file,
so the app applies exactly the same steps. Next, Pearly will show the app."
