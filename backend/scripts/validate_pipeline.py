
import pandas as pd
import duckdb
from pathlib import Path
from math import isclose

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
COMBINED_DIR = PROCESSED_DIR / "combined"

CLEANED_FILE = COMBINED_DIR / "cleaned_cloud_billing.parquet"
FOCUS_FILE = COMBINED_DIR / "focus_standardized.parquet"

ANALYSIS_DIR = COMBINED_DIR / "cloud_cost_analysis"

REPORT_FILE = COMBINED_DIR / "pipeline_validation_report.csv"

EXPECTED_PROVIDER_ROWS = 720
EXPECTED_TOTAL_ROWS = 2160

results = []

# ==========================================
# 2. VALIDATION FUNCTION
# ==========================================

def add_result(test_name, status, details):
    results.append({
        "Test": test_name,
        "Status": status,
        "Details": str(details)
    })

    symbol = "PASS" if status == "PASS" else "FAIL"
    print(f"[{symbol}] {test_name}: {details}")


def check_file(file_path, test_name):
    if file_path.exists():
        add_result(test_name, "PASS", "File exists")
        return True

    add_result(test_name, "FAIL", f"File not found: {file_path}")
    return False


# ==========================================
# 3. START VALIDATION
# ==========================================

print("=" * 65)
print("FINOPSFLOW - WEEK 1 PIPELINE VALIDATION")
print("=" * 65)

# ==========================================
# 4. CHECK RAW CSV FILES
# ==========================================

print("\n========== RAW DATA VALIDATION ==========")

raw_files = {
    "AWS": RAW_DIR / "aws" / "aws_billing.csv",
    "Azure": RAW_DIR / "azure" / "azure_billing.csv",
    "GCP": RAW_DIR / "gcp" / "gcp_billing.csv"
}

raw_data = {}

for provider, file_path in raw_files.items():

    if check_file(file_path, f"{provider} raw CSV file"):

        try:
            data = pd.read_csv(file_path)
            raw_data[provider] = data

            status = (
                "PASS"
                if len(data) == EXPECTED_PROVIDER_ROWS
                else "FAIL"
            )

            add_result(
                f"{provider} raw record count",
                status,
                f"Found {len(data)} records; expected {EXPECTED_PROVIDER_ROWS}"
            )

        except Exception as error:
            add_result(
                f"{provider} raw CSV reading",
                "FAIL",
                error
            )

# ==========================================
# 5. CHECK INDIVIDUAL PARQUET FILES
# ==========================================

print("\n========== INDIVIDUAL PARQUET VALIDATION ==========")

individual_parquet = {
    "AWS": PROCESSED_DIR / "aws" / "aws_billing.parquet",
    "Azure": PROCESSED_DIR / "azure" / "azure_billing.parquet",
    "GCP": PROCESSED_DIR / "gcp" / "gcp_billing.parquet"
}

for provider, file_path in individual_parquet.items():

    if check_file(file_path, f"{provider} Parquet file"):

        try:
            data = pd.read_parquet(file_path)

            status = (
                "PASS"
                if len(data) == EXPECTED_PROVIDER_ROWS
                else "FAIL"
            )

            add_result(
                f"{provider} Parquet record count",
                status,
                f"Found {len(data)} records"
            )

        except Exception as error:
            add_result(
                f"{provider} Parquet reading",
                "FAIL",
                error
            )

# ==========================================
# 6. CHECK CLEANED DATASET
# ==========================================

print("\n========== CLEANED DATA VALIDATION ==========")

cleaned_df = None

if check_file(CLEANED_FILE, "Cleaned Parquet file"):

    try:
        cleaned_df = pd.read_parquet(CLEANED_FILE)

        add_result(
            "Cleaned dataset record count",
            "PASS" if len(cleaned_df) == EXPECTED_TOTAL_ROWS else "FAIL",
            f"Found {len(cleaned_df)} records"
        )

        expected_providers = {"AWS", "Azure", "GCP"}

        actual_providers = set(
            cleaned_df["CloudProvider"].dropna().unique()
        )

        add_result(
            "Cleaned provider names",
            "PASS" if actual_providers == expected_providers else "FAIL",
            f"Found providers: {sorted(actual_providers)}"
        )

    except Exception as error:
        add_result("Cleaned dataset reading", "FAIL", error)

# ==========================================
# 7. CHECK STANDARDIZED DATASET
# ==========================================

print("\n========== STANDARDIZED DATA VALIDATION ==========")

focus_df = None

expected_columns = [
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

if check_file(FOCUS_FILE, "FOCUS standardized file"):

    try:
        focus_df = pd.read_parquet(FOCUS_FILE)

        add_result(
            "Standardized record count",
            "PASS" if len(focus_df) == EXPECTED_TOTAL_ROWS else "FAIL",
            f"Found {len(focus_df)} records"
        )

        add_result(
            "Standardized column names",
            "PASS" if list(focus_df.columns) == expected_columns else "FAIL",
            f"Found {len(focus_df.columns)} columns"
        )

        required_columns = [
            "ProviderName",
            "ChargePeriodStart",
            "ConsumedQuantity",
            "BilledCost",
            "BillingCurrency"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in focus_df.columns
        ]

        add_result(
            "Required columns",
            "PASS" if not missing_columns else "FAIL",
            f"Missing columns: {missing_columns}"
        )

        if not missing_columns:

            null_count = int(
                focus_df[required_columns].isnull().sum().sum()
            )

            add_result(
                "Required field missing values",
                "PASS" if null_count == 0 else "FAIL",
                f"Missing values found: {null_count}"
            )

        if "BilledCost" in focus_df.columns:

            negative_costs = int(
                (focus_df["BilledCost"] < 0).sum()
            )

            add_result(
                "Negative billing costs",
                "PASS" if negative_costs == 0 else "FAIL",
                f"Negative cost records: {negative_costs}"
            )

        if "ProviderName" in focus_df.columns:

            provider_counts = focus_df["ProviderName"].value_counts()

            for provider in ["AWS", "Azure", "GCP"]:

                count = int(provider_counts.get(provider, 0))

                add_result(
                    f"{provider} standardized records",
                    "PASS" if count == EXPECTED_PROVIDER_ROWS else "FAIL",
                    f"Found {count} records"
                )

    except Exception as error:
        add_result("Standardized dataset reading", "FAIL", error)

# ==========================================
# 8. COST RECONCILIATION
# ==========================================

print("\n========== COST RECONCILIATION ==========")

if focus_df is not None:

    raw_cost_columns = {
        "AWS": "UnblendedCost",
        "Azure": "Cost",
        "GCP": "Cost"
    }

    for provider, cost_column in raw_cost_columns.items():

        if provider in raw_data:

            original_total = pd.to_numeric(
                raw_data[provider][cost_column],
                errors="coerce"
            ).sum()

            standardized_total = focus_df.loc[
                focus_df["ProviderName"] == provider,
                "BilledCost"
            ].sum()

            matched = isclose(
                float(original_total),
                float(standardized_total),
                abs_tol=0.01
            )

            add_result(
                f"{provider} cost reconciliation",
                "PASS" if matched else "FAIL",
                f"Raw: {original_total:.2f}, Standardized: {standardized_total:.2f}"
            )

# ==========================================
# 9. DUCKDB VALIDATION
# ==========================================

print("\n========== DUCKDB VALIDATION ==========")

if focus_df is not None:

    try:
        con = duckdb.connect(database=":memory:")

        parquet_path = FOCUS_FILE.as_posix().replace("'", "''")

        duckdb_summary = con.execute(f"""
            SELECT
                ProviderName,
                COUNT(*) AS total_records,
                ROUND(SUM(BilledCost), 2) AS total_cost
            FROM read_parquet('{parquet_path}')
            GROUP BY ProviderName
            ORDER BY ProviderName
        """).df()

        print("\nDuckDB Provider Summary:")
        print(duckdb_summary.to_string(index=False))

        duckdb_count = con.execute(f"""
            SELECT COUNT(*)
            FROM read_parquet('{parquet_path}')
        """).fetchone()[0]

        add_result(
            "DuckDB Parquet query",
            "PASS" if duckdb_count == EXPECTED_TOTAL_ROWS else "FAIL",
            f"DuckDB returned {duckdb_count} records"
        )

        con.close()

    except Exception as error:
        add_result("DuckDB validation", "FAIL", error)

# ==========================================
# 10. CHECK DAY 6 ANALYSIS REPORTS
# ==========================================

print("\n========== ANALYSIS REPORT VALIDATION ==========")

analysis_files = [
    "provider_cost_summary.csv",
    "service_cost_summary.csv",
    "region_cost_summary.csv",
    "daily_cost_summary.csv",
    "monthly_cost_summary.csv",
    "top_10_resources.csv",
    "provider_usage_summary.csv",
    "cost_contribution.csv"
]

for file_name in analysis_files:

    file_path = ANALYSIS_DIR / file_name

    check_file(
        file_path,
        f"Analysis report: {file_name}"
    )

# ==========================================
# 11. SAVE VALIDATION REPORT
# ==========================================

print("\n========== FINAL VALIDATION SUMMARY ==========")

report_df = pd.DataFrame(results)

REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

report_df.to_csv(REPORT_FILE, index=False)

passed = int((report_df["Status"] == "PASS").sum())
failed = int((report_df["Status"] == "FAIL").sum())

total_tests = len(report_df)

print("\nTotal Tests:", total_tests)
print("Passed:", passed)
print("Failed:", failed)

print("\nValidation Report Saved:")
print(REPORT_FILE)

# ==========================================
# 12. FINAL STATUS
# ==========================================

if failed == 0:
    print("\nWEEK 1 PIPELINE VALIDATION SUCCESSFUL!")
else:
    print("\nWEEK 1 PIPELINE VALIDATION HAS FAILURES.")
    print("Please fix failed checks before proceeding.")

print("=" * 65)
