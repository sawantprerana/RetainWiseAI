
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


df = pd.read_csv(BASE_DIR / "EMP_cleaned.csv")

print("Original dataset shape:", df.shape)


if "Attrition" not in df.columns:
    raise ValueError("Attrition column not found in the dataset.")


y = df["Attrition"].map({"Yes": 1, "No": 0})

if y.isnull().any():
    raise ValueError(
        "Attrition contains missing or unexpected values. "
        "Check df['Attrition'].value_counts(dropna=False)."
    )


X = df.drop(columns=["Attrition"])


id_columns = [
    col for col in X.columns
    if col.lower() in ["employeeid", "employee_id", "employeecount",
                       "standardhours", "over18"]
]

X = X.drop(columns=id_columns, errors="ignore")


X = pd.get_dummies(X, drop_first=True, dtype=int)


encoded_df = X.copy()
encoded_df["Attrition"] = y

output_path = BASE_DIR / "EMP_encoded.csv"
encoded_df.to_csv(output_path, index=False)

print("\nEncoded dataset shape:", encoded_df.shape)
print("\nFirst 5 rows:")
print(encoded_df.head())
print("\nSaved encoded dataset to:", output_path)
