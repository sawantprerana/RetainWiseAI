
import pandas as pd
import joblib
from pathlib import Path
from itertools import product

BASE_DIR = Path(__file__).resolve().parent
model = joblib.load(BASE_DIR / "attrition_model.pkl")

features = [
    "Age",
    "MonthlyIncome",
    "JobLevel",
    "YearsAtCompany",
    "OverTime_Yes"
]


ages = [25, 30, 35, 40]
incomes = [20000, 30000, 40000, 50000, 60000, 80000, 100000]
job_levels = [1, 2, 3]
years = [0, 1, 2, 3, 5, 8, 10]
overtime_values = [1, 0]

rows = list(product(
    ages, incomes, job_levels, years, overtime_values
))

X = pd.DataFrame(rows, columns=features)

classifier = model.named_steps["classifier"]
classes = list(classifier.classes_)

yes_index = next(
    (i for i, label in enumerate(classes)
     if str(label).strip().lower() in ["yes", "1", "true"]),
    None
)

if yes_index is None:
    raise ValueError(f"Attrition=Yes not found. Classes: {classes}")

X["Probability"] = model.predict_proba(X[features])[:, yes_index] * 100

high_risk = X[X["Probability"] >= 60].sort_values(
    "Probability", ascending=False
)

if high_risk.empty:
    print("No tested combination reached 60% risk.")
    print("\nTop 10 combinations:")
    print(X.sort_values("Probability", ascending=False)
          .head(10).to_string(index=False))
else:
    print("High Risk combinations (60% or above):")
    print(high_risk.head(20).to_string(index=False))
