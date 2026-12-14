
import pandas as pd
from pathlib import Path


# -----------------------------------------
# 1. PROJECT PATH
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"


# -----------------------------------------
# 2. READ AWS BILLING DATA
# -----------------------------------------

aws_file = RAW_DIR / "aws" / "aws_billing.csv"

aws_df = pd.read_csv(aws_file)

print("\n========== AWS BILLING DATA ==========")

print("\nFirst 5 Records:")
print(aws_df.head())

print("\nLast 5 Records:")
print(aws_df.tail())

print("\nDataset Shape:")
print(aws_df.shape)

print("\nColumn Names:")
print(aws_df.columns.tolist())

print("\nDataset Information:")
aws_df.info()

print("\nStatistical Summary:")
print(aws_df.describe())


# -----------------------------------------
# 3. READ AZURE BILLING DATA
# -----------------------------------------

azure_file = RAW_DIR / "azure" / "azure_billing.csv"

azure_df = pd.read_csv(azure_file)

print("\n========== AZURE BILLING DATA ==========")

print("\nFirst 5 Records:")
print(azure_df.head())

print("\nDataset Shape:")
print(azure_df.shape)

print("\nColumn Names:")
print(azure_df.columns.tolist())

print("\nStatistical Summary:")
print(azure_df.describe())


# -----------------------------------------
# 4. READ GCP BILLING DATA
# -----------------------------------------

gcp_file = RAW_DIR / "gcp" / "gcp_billing.csv"

gcp_df = pd.read_csv(gcp_file)

print("\n========== GCP BILLING DATA ==========")

print("\nFirst 5 Records:")
print(gcp_df.head())

print("\nDataset Shape:")
print(gcp_df.shape)

print("\nColumn Names:")
print(gcp_df.columns.tolist())

print("\nStatistical Summary:")
print(gcp_df.describe())


# -----------------------------------------
# 5. CHECK MISSING VALUES
# -----------------------------------------

print("\n========== MISSING VALUE CHECK ==========")

print("AWS Missing Values:")
print(aws_df.isnull().sum())

print("\nAzure Missing Values:")
print(azure_df.isnull().sum())

print("\nGCP Missing Values:")
print(gcp_df.isnull().sum())


# -----------------------------------------
# 6. CHECK DUPLICATE RECORDS
# -----------------------------------------

print("\n========== DUPLICATE CHECK ==========")

print("AWS Duplicates:", aws_df.duplicated().sum())

print("Azure Duplicates:", azure_df.duplicated().sum())

print("GCP Duplicates:", gcp_df.duplicated().sum())


# -----------------------------------------
# 7. CHECK TOTAL BILLING COST
# -----------------------------------------

print("\n========== TOTAL CLOUD COST ==========")

print(
    "AWS Total Cost:",
    round(aws_df["UnblendedCost"].sum(), 2)
)

print(
    "Azure Total Cost:",
    round(azure_df["Cost"].sum(), 2)
)

print(
    "GCP Total Cost:",
    round(gcp_df["Cost"].sum(), 2)
)

print("\nCSV INSPECTION COMPLETED SUCCESSFULLY!")
