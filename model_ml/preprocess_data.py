
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


file_path = BASE_DIR / "EMP.csv"
df = pd.read_csv(file_path)


print("Original dataset shape:", df.shape)


df = df.drop_duplicates()

print("\nDataset shape after removing duplicates:", df.shape)


print("\nMissing values:")
print(df.isnull().sum())


if "Attrition" in df.columns:
    print("\nAttrition distribution:")
    print(df["Attrition"].value_counts(dropna=False))
else:
    print("\nError: Attrition column not found.")


output_path = BASE_DIR / "EMP_cleaned.csv"
df.to_csv(output_path, index=False)

print("\nCleaned dataset saved to:", output_path)
