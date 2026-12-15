
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "processed" /
    "combined" / "all_cloud_billing.parquet"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed" / "combined"
OUTPUT_FILE = OUTPUT_DIR / "cleaned_cloud_billing.parquet"
REPORT_FILE = OUTPUT_DIR / "data_quality_report.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("FINOPSFLOW - DATA CLEANING AND VALIDATION")
print("=" * 60)

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_parquet(INPUT_FILE)

print("\nOriginal Dataset Shape:", df.shape)
original_rows = len(df)

# ==========================================
# 3. CHECK MISSING VALUES
# ==========================================

print("\n========== MISSING VALUE CHECK ==========")

print(df.isnull().sum())

# ==========================================
# 4. CHECK DUPLICATES
# ==========================================

print("\n========== DUPLICATE CHECK ==========")

duplicate_count = df.duplicated().sum()

print("Duplicate Records:", duplicate_count)

df = df.drop_duplicates().copy()

# ==========================================
# 5. VALIDATE DATE COLUMNS
# ==========================================

date_columns = [
    "UsageStartDate",
    "UsageDate",
    "UsageStartTime"
]

for column in date_columns:
    df[column] = pd.to_datetime(
        df[column],
        errors="coerce"
    )

# ==========================================
# 6. VALIDATE NUMERIC COLUMNS
# ==========================================

numeric_columns = [
    "UsageAmount",
    "UnblendedCost",
    "Quantity",
    "Cost"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# ==========================================
# 7. PROVIDER-WISE VALIDATION
# ==========================================

print("\n========== PROVIDER VALIDATION ==========")

# AWS validation
aws_mask = df["CloudProvider"] == "AWS"

df.loc[
    aws_mask & (
        df["UsageStartDate"].isna() |
        df["UsageAmount"].isna() |
        df["UnblendedCost"].isna() |
        (df["UsageAmount"] < 0) |
        (df["UnblendedCost"] < 0)
    ),
    "CloudProvider"
] = "INVALID"

# Azure validation
azure_mask = df["CloudProvider"] == "Azure"

df.loc[
    azure_mask & (
        df["UsageDate"].isna() |
        df["Quantity"].isna() |
        df["Cost"].isna() |
        (df["Quantity"] < 0) |
        (df["Cost"] < 0)
    ),
    "CloudProvider"
] = "INVALID"

# GCP validation
gcp_mask = df["CloudProvider"] == "GCP"

df.loc[
    gcp_mask & (
        df["UsageStartTime"].isna() |
        df["UsageAmount"].isna() |
        df["Cost"].isna() |
        (df["UsageAmount"] < 0) |
        (df["Cost"] < 0)
    ),
    "CloudProvider"
] = "INVALID"

# ==========================================
# 8. REMOVE INVALID RECORDS
# ==========================================

invalid_count = (df["CloudProvider"] == "INVALID").sum()

df = df[df["CloudProvider"] != "INVALID"].copy()

print("Invalid Records Removed:", invalid_count)

# ==========================================
# 9. CHECK FINAL DATA
# ==========================================

print("\n========== CLEANED DATA SUMMARY ==========")

print("Original Rows:", original_rows)
print("Final Rows:", len(df))
print("Removed Duplicate Rows:", duplicate_count)
print("Removed Invalid Rows:", invalid_count)
print("Final Dataset Shape:", df.shape)

print("\nProvider-wise Records:")
print(df["CloudProvider"].value_counts())

print("\nProvider-wise Cost Summary:")

cost_summary = pd.DataFrame({
    "AWS": [
        df.loc[df["CloudProvider"] == "AWS", "UnblendedCost"].sum()
    ],
    "Azure": [
        df.loc[df["CloudProvider"] == "Azure", "Cost"].sum()
    ],
    "GCP": [
        df.loc[df["CloudProvider"] == "GCP", "Cost"].sum()
    ]
})

print(cost_summary.round(2).to_string(index=False))

# ==========================================
# 10. GENERATE DATA QUALITY REPORT
# ==========================================

quality_report = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(dtype) for dtype in df.dtypes],
    "Missing_Values": df.isnull().sum().values,
    "Unique_Values": df.nunique().values
})

quality_report.to_csv(REPORT_FILE, index=False)

# ==========================================
# 11. SAVE CLEANED DATA
# ==========================================

df.to_parquet(
    OUTPUT_FILE,
    engine="pyarrow",
    compression="snappy",
    index=False
)

# ==========================================
# 12. FINAL VERIFICATION
# ==========================================

cleaned_check = pd.read_parquet(OUTPUT_FILE)

print("\nSaved File:", OUTPUT_FILE)
print("Quality Report:", REPORT_FILE)
print("Verified Cleaned Rows:", len(cleaned_check))

assert len(cleaned_check) == len(df)

print("\n" + "=" * 60)
print("DAY 4 DATA CLEANING COMPLETED SUCCESSFULLY!")
print("=" * 60)
