import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


file_path = BASE_DIR / "EMP.csv"
df = pd.read_csv(file_path)

print("First 5 rows:")
print(df.head())

print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nMissing values:")
print(df.isnull().sum())

print("\nAttrition counts:")
if "Attrition" in df.columns:
    print(df["Attrition"].value_counts(dropna=False))
else:
    print("Attrition column not found.")
