# Video parts 1 and 6 - Mio (target 1:30 each)

## Part 1: Introduction. File name: 01_Mio_intro.mp4
"Good day! I'm Mio, and this is our CS 105 project on customer churn. Churn happens when customers leave a company. For a telecom company, every customer who leaves means lost income.

The company cannot contact everyone, so retention staff need to know whom to check on first, and what to talk about.

Our users are retention and customer service staff who may have no machine learning background. So our system has to be simple to use and easy to understand.

Our objectives were to compare four algorithms, choose one using cross-validation, and deploy it in a web app that explains its predictions.

We used IBM sample data about a fictional telecom company. Next, my groupmates will walk you through our work."

## Part 6: Limitations, ethics and closing. File name: 06_Mio_closing.mp4
"Our system has limitations. First, we tuned and compared the models using the same five folds, so the cross-validation scores are slightly optimistic. Second, our data is sample data about a fictional company, so results may differ with real customers. Third, the model does not say when a customer will leave, or whether an offer will keep them. It is also weak on long contracts, where it misses most churners. And it flags senior customers more often, although they also churn more.

On ethics, a prediction is not a verdict. In our test, the model caught 265 of 374 customers who left, but it missed 109 and raised 220 false alarms. Staff should use it to decide whom to check on first, and still use their own judgment. The factors it shows are associations, not causes.

To conclude, our Logistic Regression model reached a test ROC-AUC of 0.836, a macro F1 of 0.725 and a churn recall of 0.709, meeting all three of our targets. Thank you for watching!"
