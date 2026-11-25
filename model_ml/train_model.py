import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent


df = pd.read_csv(BASE_DIR / "EMP_encoded.csv")


feature_names = [
    "Age",
    "MonthlyIncome",
    "JobLevel",
    "YearsAtCompany",
    "OverTime_Yes",
]


X = df[feature_names]
y = df["Attrition"]



X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000))
])


model.fit(X_train, y_train)

joblib.dump(
    X.columns.tolist(),
    BASE_DIR / "model_features.pkl"
)

print("\nModel feature names saved successfully.")


y_pred = model.predict(X_test)


print("Accuracy:", round(accuracy_score(y_test, y_pred) * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


model_path = BASE_DIR / "attrition_model.pkl"
joblib.dump(model, model_path)

print("\nModel saved successfully at:", model_path)
