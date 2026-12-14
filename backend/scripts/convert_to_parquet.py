
import pandas as pd
from pathlib import Path


# ------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Create output directories
for provider in ["aws", "azure", "gcp", "combined"]:
    (PROCESSED_DIR / provider).mkdir(
        parents=True,
        exist_ok=True
    )


# ------------------------------------------------
# 2. READ CSV FILES
# ------------------------------------------------

print("=" * 55)
print("FINOPSFLOW - CSV TO PARQUET CONVERSION")
print("=" * 55)

aws_df = pd.read_csv(
    RAW_DIR / "aws" / "aws_billing.csv"
)

azure_df = pd.read_csv(
    RAW_DIR / "azure" / "azure_billing.csv"
)

gcp_df = pd.read_csv(
    RAW_DIR / "gcp" / "gcp_billing.csv"
)


# ------------------------------------------------
# 3. ADD CLOUD PROVIDER INFORMATION
# ------------------------------------------------

aws_df.insert(0, "CloudProvider", "AWS")

azure_df.insert(0, "CloudProvider", "Azure")

gcp_df.insert(0, "CloudProvider", "GCP")


# ------------------------------------------------
# 4. NORMALIZE DATE AND NUMERIC DATA TYPES
# ------------------------------------------------

aws_df["UsageStartDate"] = pd.to_datetime(
    aws_df["UsageStartDate"],
    errors="coerce"
)

azure_df["UsageDate"] = pd.to_datetime(
    azure_df["UsageDate"],
    errors="coerce"
)

gcp_df["UsageStartTime"] = pd.to_datetime(
    gcp_df["UsageStartTime"],
    errors="coerce"
)

aws_df["UsageAmount"] = pd.to_numeric(
    aws_df["UsageAmount"],
    errors="coerce"
)

aws_df["UnblendedCost"] = pd.to_numeric(
    aws_df["UnblendedCost"],
    errors="coerce"
)

azure_df["Quantity"] = pd.to_numeric(
    azure_df["Quantity"],
    errors="coerce"
)

azure_df["Cost"] = pd.to_numeric(
    azure_df["Cost"],
    errors="coerce"
)

gcp_df["UsageAmount"] = pd.to_numeric(
    gcp_df["UsageAmount"],
    errors="coerce"
)

gcp_df["Cost"] = pd.to_numeric(
    gcp_df["Cost"],
    errors="coerce"
)


# ------------------------------------------------
# 5. SAVE INDIVIDUAL PROVIDER PARQUET FILES
# ------------------------------------------------

aws_parquet = PROCESSED_DIR / "aws" / "aws_billing.parquet"

azure_parquet = PROCESSED_DIR / "azure" / "azure_billing.parquet"

gcp_parquet = PROCESSED_DIR / "gcp" / "gcp_billing.parquet"


aws_df.to_parquet(
    aws_parquet,
    engine="pyarrow",
    compression="snappy",
    index=False
)

azure_df.to_parquet(
    azure_parquet,
    engine="pyarrow",
    compression="snappy",
    index=False
)

gcp_df.to_parquet(
    gcp_parquet,
    engine="pyarrow",
    compression="snappy",
    index=False
)

print("\nIndividual Parquet files created successfully!")


# ------------------------------------------------
# 6. COMBINE ALL THREE PROVIDERS
# ------------------------------------------------

combined_df = pd.concat(
    [aws_df, azure_df, gcp_df],
    ignore_index=True,
    sort=False
)

print("\nCombined Dataset Information:")

print("Total Rows:", len(combined_df))

print("Total Columns:", len(combined_df.columns))

print("\nProvider-wise Record Count:")

print(combined_df["CloudProvider"].value_counts())


# ------------------------------------------------
# 7. SAVE COMBINED PARQUET FILE
# ------------------------------------------------

combined_parquet = (
    PROCESSED_DIR / "combined" / "all_cloud_billing.parquet"
)

combined_df.to_parquet(
    combined_parquet,
    engine="pyarrow",
    compression="snappy",
    index=False
)

print("\nCombined Parquet file created successfully!")


# ------------------------------------------------
# 8. READ PARQUET FILES AGAIN
# ------------------------------------------------

print("\n========== PARQUET VERIFICATION ==========")

aws_check = pd.read_parquet(aws_parquet)

azure_check = pd.read_parquet(azure_parquet)

gcp_check = pd.read_parquet(gcp_parquet)

combined_check = pd.read_parquet(combined_parquet)

print("AWS Parquet Records:", len(aws_check))

print("Azure Parquet Records:", len(azure_check))

print("GCP Parquet Records:", len(gcp_check))

print("Combined Parquet Records:", len(combined_check))


# ------------------------------------------------
# 9. VERIFY RECORD COUNTS
# ------------------------------------------------

assert len(aws_check) == len(aws_df)

assert len(azure_check) == len(azure_df)

assert len(gcp_check) == len(gcp_df)

assert len(combined_check) == (
    len(aws_df) + len(azure_df) + len(gcp_df)
)

print("\nAll record counts verified successfully!")


# ------------------------------------------------
# 10. CHECK PROVIDER-WISE COST
# ------------------------------------------------

print("\n========== PROVIDER COST SUMMARY ==========")

cost_summary = pd.DataFrame({
    "AWS": [aws_check["UnblendedCost"].sum()],
    "Azure": [azure_check["Cost"].sum()],
    "GCP": [gcp_check["Cost"].sum()]
})

print(cost_summary.round(2).to_string(index=False))


# ------------------------------------------------
# 11. COMPARE FILE SIZES
# ------------------------------------------------

print("\n========== FILE SIZE COMPARISON ==========")

file_pairs = [
    (
        "AWS",
        RAW_DIR / "aws" / "aws_billing.csv",
        aws_parquet
    ),
    (
        "Azure",
        RAW_DIR / "azure" / "azure_billing.csv",
        azure_parquet
    ),
    (
        "GCP",
        RAW_DIR / "gcp" / "gcp_billing.csv",
        gcp_parquet
    )
]

for provider, csv_file, parquet_file in file_pairs:

    csv_size = csv_file.stat().st_size / 1024

    parquet_size = parquet_file.stat().st_size / 1024

    print(f"\n{provider}")

    print(f"CSV Size: {csv_size:.2f} KB")

    print(f"Parquet Size: {parquet_size:.2f} KB")


# ------------------------------------------------
# 12. FINAL OUTPUT
# ------------------------------------------------

print("\n" + "=" * 55)

print("FINOPSFLOW DATA INGESTION COMPLETED!")

print("AWS, Azure and GCP CSV files converted.")

print("Individual Parquet files saved.")

print("Combined Parquet file saved.")

print("All records verified.")

print("=" * 55)
