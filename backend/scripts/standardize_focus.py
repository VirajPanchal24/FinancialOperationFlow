
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "cleaned_cloud_billing.parquet"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed" / "combined"

OUTPUT_FILE = OUTPUT_DIR / "focus_standardized.parquet"

OUTPUT_CSV = OUTPUT_DIR / "focus_standardized.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("FINOPSFLOW - FOCUS DATA STANDARDIZATION")
print("=" * 65)

# ==========================================
# 2. LOAD CLEANED DATA
# ==========================================

df = pd.read_parquet(INPUT_FILE)

print("\nOriginal Dataset Shape:", df.shape)
print("\nCloud Provider Records:")
print(df["CloudProvider"].value_counts())

# ==========================================
# 3. CREATE STANDARDIZED DATAFRAMES
# ==========================================

# AWS STANDARDIZATION

aws = df[df["CloudProvider"] == "AWS"].copy()

aws_standard = pd.DataFrame({
    "ProviderName": "AWS",
    "BillingAccountId": aws["LinkedAccountId"],
    "ServiceName": aws["ProductName"],
    "ResourceId": aws["ResourceId"],
    "RegionId": aws["Region"],
    "ChargePeriodStart": aws["UsageStartDate"],
    "ConsumedQuantity": aws["UsageAmount"],
    "BilledCost": aws["UnblendedCost"],
    "BillingCurrency": aws["Currency"]
})

# AZURE STANDARDIZATION

azure = df[df["CloudProvider"] == "Azure"].copy()

azure_standard = pd.DataFrame({
    "ProviderName": "Azure",
    "BillingAccountId": azure["SubscriptionId"],
    "ServiceName": azure["ServiceName"],
    "ResourceId": azure["ResourceId"],
    "RegionId": azure["Region"],
    "ChargePeriodStart": azure["UsageDate"],
    "ConsumedQuantity": azure["Quantity"],
    "BilledCost": azure["Cost"],
    "BillingCurrency": azure["Currency"]
})

# GCP STANDARDIZATION

gcp = df[df["CloudProvider"] == "GCP"].copy()

gcp_standard = pd.DataFrame({
    "ProviderName": "GCP",
    "BillingAccountId": gcp["ProjectId"],
    "ServiceName": gcp["ServiceDescription"],
    "ResourceId": gcp["ResourceName"],
    "RegionId": gcp["Region"],
    "ChargePeriodStart": gcp["UsageStartTime"],
    "ConsumedQuantity": gcp["UsageAmount"],
    "BilledCost": gcp["Cost"],
    "BillingCurrency": gcp["Currency"]
})

print("\nAWS Standardized Records:", len(aws_standard))
print("Azure Standardized Records:", len(azure_standard))
print("GCP Standardized Records:", len(gcp_standard))

# ==========================================
# 4. COMBINE ALL PROVIDERS
# ==========================================

focus_df = pd.concat(
    [aws_standard, azure_standard, gcp_standard],
    ignore_index=True
)

# ==========================================
# 5. ADD EXTRA STANDARDIZED COLUMNS
# ==========================================

# Daily billing data: one-day charge period
focus_df["ChargePeriodEnd"] = (
    focus_df["ChargePeriodStart"] + pd.Timedelta(days=1)
)

focus_df["ChargeCategory"] = "Usage"

focus_df["DataSource"] = (
    "Mock " + focus_df["ProviderName"] + " Billing Data"
)

# ==========================================
# 6. REORDER COLUMNS
# ==========================================

focus_columns = [
    "ProviderName",
    "BillingAccountId",
    "ServiceName",
    "ResourceId",
    "RegionId",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "ConsumedQuantity",
    "BilledCost",
    "BillingCurrency",
    "ChargeCategory",
    "DataSource"
]

focus_df = focus_df[focus_columns]

# ==========================================
# 7. DATA TYPE VALIDATION
# ==========================================

focus_df["ChargePeriodStart"] = pd.to_datetime(
    focus_df["ChargePeriodStart"]
)

focus_df["ChargePeriodEnd"] = pd.to_datetime(
    focus_df["ChargePeriodEnd"]
)

focus_df["ConsumedQuantity"] = pd.to_numeric(
    focus_df["ConsumedQuantity"],
    errors="coerce"
)

focus_df["BilledCost"] = pd.to_numeric(
    focus_df["BilledCost"],
    errors="coerce"
)

# ==========================================
# 8. CHECK STANDARDIZED DATA
# ==========================================

print("\n========== STANDARDIZED DATA ==========")

print("\nFirst 10 Records:")
print(focus_df.head(10).to_string(index=False))

print("\nDataset Shape:", focus_df.shape)

print("\nStandardized Columns:")
print(focus_df.columns.tolist())

print("\nProvider-wise Record Count:")
print(focus_df["ProviderName"].value_counts())

# ==========================================
# 9. COST SUMMARY
# ==========================================

print("\n========== PROVIDER COST SUMMARY ==========")

cost_summary = (
    focus_df.groupby("ProviderName")["BilledCost"]
    .sum()
    .round(2)
)

print(cost_summary)

print("\nTotal Cloud Cost:",
      round(focus_df["BilledCost"].sum(), 2))

# ==========================================
# 10. DATA QUALITY VALIDATION
# ==========================================

print("\n========== DATA QUALITY CHECK ==========")

print("Missing Values:")
print(focus_df.isnull().sum())

print("\nDuplicate Records:", focus_df.duplicated().sum())

assert focus_df["ProviderName"].isin(
    ["AWS", "Azure", "GCP"]
).all()

assert focus_df["BilledCost"].notna().all()

assert focus_df["ChargePeriodStart"].notna().all()

assert len(focus_df) == len(df)

print("\nAll standardization checks passed!")

# ==========================================
# 11. SAVE PARQUET AND CSV
# ==========================================

focus_df.to_parquet(
    OUTPUT_FILE,
    engine="pyarrow",
    compression="snappy",
    index=False
)

focus_df.to_csv(
    OUTPUT_CSV,
    index=False
)

print("\nParquet File Saved:", OUTPUT_FILE)
print("CSV File Saved:", OUTPUT_CSV)

# ==========================================
# 12. FINAL VERIFICATION
# ==========================================

verify_df = pd.read_parquet(OUTPUT_FILE)

print("\nVerified Parquet Records:", len(verify_df))
print("Verified Columns:", len(verify_df.columns))

assert len(verify_df) == len(focus_df)
assert list(verify_df.columns) == focus_columns

print("\n" + "=" * 65)
print("FOCUS STANDARDIZATION COMPLETED SUCCESSFULLY!")
print("=" * 65)
