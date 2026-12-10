# Checkpoint 3 answers

Chapter 3: Machine Learning Foundations. Try the questions before reading these.

1. **Problem types (Outcome 1)** Next month's repayment amount is a number, so it is regression. Grouping customers with no labels is clustering, which is unsupervised. Approving a loan is a yes-or-no decision, so it is classification, usually by predicting the probability of default and applying a threshold.

2. **Data leakage (Outcome 2)** Leakage is information reaching the model during training that would not be available when it makes real predictions, so the scores look better than the model is. Target leakage: a feature that contains the answer, such as a "days overdue" column in a default model. Train-test contamination: the test data shapes training, for example a scaler fitted on the full dataset before splitting. Time leakage: training on the future to predict the past, such as using 2026 loans to "predict" 2025 defaults.

3. **Accuracy on rare classes (Outcome 4)** Only about 3% of Naledi's loans defaulted, so a model that never predicts default scores about 97% accuracy and catches nothing. Report precision and recall for the default class, the confusion matrix, and average precision, and choose the threshold with the people who bear the costs.

4. **Preprocessing inside the pipeline (Outcome 5)** Cross-validation refits everything on each training fold. A scaler or selector fitted outside the pipeline has already seen the validation folds, so each score is contaminated. Listing 3.8 shows how large the effect can be: 0.87 with the leak against 0.48 without it, on data with no signal.

5. **Metrics by hand (Outcome 4)** Precision = 30 ÷ (30 + 20) = 0.60. Recall = 30 ÷ (30 + 10) = 0.75. F1 = 2 × 0.60 × 0.75 ÷ (0.60 + 0.75) = 0.90 ÷ 1.35 ≈ 0.67.

6. **MAE and RMSE (Outcome 4)** MAE = (2 + 1 + 3 + 4) ÷ 4 = 2.5. RMSE = √((4 + 1 + 9 + 16) ÷ 4) = √7.5 ≈ 2.74. RMSE is larger because squaring gives the error of 4 more weight.

7. **Find the leak (Outcome 2)** The scaler is fitted on all of `X` before the split, so the test rows influence the means and standard deviations used to scale the training rows. Split first, then fit the scaler on `X_train` only, or put the scaler and model in a pipeline and call `fit(X_train, y_train)`.

8. **Choosing depth on the test set (Outcome 3)** Picking the depth with the best test score uses the test set to tune the model, so it is no longer an untouched estimate, and the differences between depths in Listing 3.4 are small enough to be noise on 143 test tumours. Choose the depth with cross-validation on the training data, for example with `GridSearchCV`, and score the chosen model on the test set once.

9. **Pipeline with cross-validation (Outcome 5)** One version, checked on the breast cancer data:

```python
from sklearn.datasets import load_breast_cancer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
pipe = make_pipeline(
    SimpleImputer(strategy="median"),
    StandardScaler(),
    LogisticRegression(max_iter=1000),
)
folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
scores = cross_val_score(pipe, X, y, cv=folds, scoring="f1_macro")
print(f"Macro F1: {scores.mean():.3f} (std {scores.std():.3f})")
```

Output: `Macro F1: 0.977 (std 0.015)`. This dataset has no missing values, so the imputer changes nothing here, but the same pipeline works unchanged on data that does.

10. **What Tomás should ask for (Outcome 4)** A comparison with the "never default" baseline; precision and recall for defaults on an untouched test set, with the confusion matrix; the threshold used and the costs behind it; evidence that no feature leaks information unavailable at approval time; and the saved pipeline, so the scored model is the one that will run. Given the Global and Local Lens box, he should also ask how the model performs for applicants with little credit history.
