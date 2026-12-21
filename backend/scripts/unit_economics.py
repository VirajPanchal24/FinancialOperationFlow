
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================================
# 1. PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[1]

BILLING_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "focus_standardized.parquet"
)

ACTIVITY_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "business_activity.csv"
)

OUTPUT_DIR = BASE_DIR / "analytics" / "unit_economics"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("FINOPSFLOW - UNIT ECONOMICS ANALYSIS")
print("=" * 65)

# =====================================================
# 2. CHECK INPUT FILES
# =====================================================

if not BILLING_FILE.exists():
    raise FileNotFoundError(
        f"Billing file not found: {BILLING_FILE}"
    )

if not ACTIVITY_FILE.exists():
    raise FileNotFoundError(
        f"Business activity file not found: {ACTIVITY_FILE}. "
        "Run generate_business_activity.py first."
    )

# =====================================================
# 3. LOAD BILLING DATA
# =====================================================

billing = pd.read_parquet(BILLING_FILE)

billing["ChargePeriodStart"] = pd.to_datetime(
    billing["ChargePeriodStart"],
    errors="coerce"
)

billing["BilledCost"] = pd.to_numeric(
    billing["BilledCost"],
    errors="coerce"
)

billing = billing.dropna(
    subset=[
        "ChargePeriodStart",
        "ProviderName",
        "BilledCost"
    ]
).copy()

billing["UsageDate"] = (
    billing["ChargePeriodStart"].dt.strftime("%Y-%m-%d")
)

print("\nBilling data loaded.")
print("Billing records:", len(billing))

# =====================================================
# 4. AGGREGATE DAILY CLOUD COST
# =====================================================

daily_billing = (
    billing.groupby(
        ["UsageDate", "ProviderName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        DailyCloudCost=("BilledCost", "sum"),
        BillingRecords=("BilledCost", "size")
    )
)

daily_billing["DailyCloudCost"] = (
    daily_billing["DailyCloudCost"].round(2)
)

# =====================================================
# 5. LOAD BUSINESS ACTIVITY DATA
# =====================================================

activity = pd.read_csv(ACTIVITY_FILE)

required_activity_columns = [
    "UsageDate",
    "ProviderName",
    "ActiveCustomers",
    "Transactions",
    "APIRequests"
]

missing_columns = [
    col for col in required_activity_columns
    if col not in activity.columns
]

if missing_columns:
    raise ValueError(
        f"Missing activity columns: {missing_columns}"
    )

activity["UsageDate"] = pd.to_datetime(
    activity["UsageDate"],
    errors="coerce"
).dt.strftime("%Y-%m-%d")

for col in [
    "ActiveCustomers",
    "Transactions",
    "APIRequests"
]:
    activity[col] = pd.to_numeric(
        activity[col],
        errors="coerce"
    )

activity = activity.dropna(
    subset=required_activity_columns
).copy()

# =====================================================
# 6. VALIDATE ACTIVITY DATA
# =====================================================

if activity.duplicated(
    subset=["UsageDate", "ProviderName"]
).any():
    raise ValueError(
        "Duplicate date/provider rows found in business activity."
    )

if (
    activity[
        ["ActiveCustomers", "Transactions", "APIRequests"]
    ] < 0
).any().any():
    raise ValueError(
        "Negative business activity values found."
    )

if (
    activity[
        ["ActiveCustomers", "Transactions", "APIRequests"]
    ] <= 0
).any().any():
    raise ValueError(
        "Activity values must be greater than zero "
        "for unit economics calculations."
    )

print("\nBusiness activity data loaded.")
print("Activity records:", len(activity))

# =====================================================
# 7. MERGE COST AND BUSINESS ACTIVITY
# =====================================================

unit_df = daily_billing.merge(
    activity,
    on=["UsageDate", "ProviderName"],
    how="left",
    validate="many_to_one",
    indicator=True
)

unmatched = (unit_df["_merge"] == "left_only").sum()

print("\n========== MERGE VALIDATION ==========")
print("Total daily billing rows:", len(unit_df))
print("Rows without activity data:", unmatched)

unit_df.drop(columns=["_merge"], inplace=True)

if unmatched > 0:
    raise ValueError(
        "Some billing dates/providers have no activity data. "
        "Check business_activity.csv."
    )

# =====================================================
# 8. CALCULATE UNIT ECONOMICS
# =====================================================

unit_df["CostPerCustomer"] = (
    unit_df["DailyCloudCost"]
    / unit_df["ActiveCustomers"]
)

unit_df["CostPerTransaction"] = (
    unit_df["DailyCloudCost"]
    / unit_df["Transactions"]
)

unit_df["CostPer1000Requests"] = (
    unit_df["DailyCloudCost"]
    / unit_df["APIRequests"]
    * 1000
)

metric_columns = [
    "CostPerCustomer",
    "CostPerTransaction",
    "CostPer1000Requests"
]

unit_df[metric_columns] = unit_df[metric_columns].round(4)

unit_df["UsageDate"] = pd.to_datetime(
    unit_df["UsageDate"]
)

unit_df["Month"] = (
    unit_df["UsageDate"].dt.to_period("M").astype(str)
)

# =====================================================
# 9. DAILY UNIT ECONOMICS REPORT
# =====================================================

print("\n========== DAILY UNIT ECONOMICS ==========")

daily_report = unit_df.sort_values(
    ["UsageDate", "ProviderName"]
)

print(
    daily_report[
        [
            "UsageDate",
            "ProviderName",
            "DailyCloudCost",
            "ActiveCustomers",
            "Transactions",
            "APIRequests",
            "CostPerCustomer",
            "CostPerTransaction",
            "CostPer1000Requests"
        ]
    ].head(15).to_string(index=False)
)

# =====================================================
# 10. PROVIDER-WISE UNIT ECONOMICS
# =====================================================
# Weighted unit costs are calculated using total cost
# divided by total business activity, not the average
# of daily unit-cost ratios.

provider_summary = (
    unit_df.groupby(
        ["ProviderName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        TotalCloudCost=("DailyCloudCost", "sum"),
        TotalActiveCustomerDays=("ActiveCustomers", "sum"),
        TotalTransactions=("Transactions", "sum"),
        TotalAPIRequests=("APIRequests", "sum"),
        TotalBillingRecords=("BillingRecords", "sum")
    )
)

provider_summary["CostPerCustomer"] = (
    provider_summary["TotalCloudCost"]
    / provider_summary["TotalActiveCustomerDays"]
)

provider_summary["CostPerTransaction"] = (
    provider_summary["TotalCloudCost"]
    / provider_summary["TotalTransactions"]
)

provider_summary["CostPer1000Requests"] = (
    provider_summary["TotalCloudCost"]
    / provider_summary["TotalAPIRequests"]
    * 1000
)

provider_summary = provider_summary.round(4)

print("\n========== PROVIDER UNIT ECONOMICS ==========")

print(
    provider_summary.to_string(index=False)
)

# =====================================================
# 11. MONTHLY UNIT ECONOMICS
# =====================================================

monthly_summary = (
    unit_df.groupby(
        ["Month", "ProviderName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        TotalCloudCost=("DailyCloudCost", "sum"),
        TotalActiveCustomerDays=("ActiveCustomers", "sum"),
        TotalTransactions=("Transactions", "sum"),
        TotalAPIRequests=("APIRequests", "sum")
    )
)

monthly_summary["CostPerCustomer"] = (
    monthly_summary["TotalCloudCost"]
    / monthly_summary["TotalActiveCustomerDays"]
)

monthly_summary["CostPerTransaction"] = (
    monthly_summary["TotalCloudCost"]
    / monthly_summary["TotalTransactions"]
)

monthly_summary["CostPer1000Requests"] = (
    monthly_summary["TotalCloudCost"]
    / monthly_summary["TotalAPIRequests"]
    * 1000
)

monthly_summary = monthly_summary.round(4)

print("\n========== MONTHLY UNIT ECONOMICS ==========")

print(monthly_summary.to_string(index=False))

# =====================================================
# 12. EXPORT REPORTS
# =====================================================

daily_report.to_csv(
    OUTPUT_DIR / "daily_unit_economics.csv",
    index=False
)

provider_summary.to_csv(
    OUTPUT_DIR / "provider_unit_economics_summary.csv",
    index=False
)

monthly_summary.to_csv(
    OUTPUT_DIR / "monthly_unit_economics.csv",
    index=False
)

daily_report.to_parquet(
    OUTPUT_DIR / "daily_unit_economics.parquet",
    engine="pyarrow",
    compression="snappy",
    index=False
)

# =====================================================
# 13. CHART - COST PER CUSTOMER
# =====================================================

plt.figure(figsize=(12, 6))

for provider in sorted(unit_df["ProviderName"].unique()):

    provider_data = unit_df[
        unit_df["ProviderName"] == provider
    ].sort_values("UsageDate")

    plt.plot(
        provider_data["UsageDate"],
        provider_data["CostPerCustomer"],
        label=provider,
        marker="."
    )

plt.title("Daily Cloud Cost per Active Customer")
plt.xlabel("Date")
plt.ylabel("Cost per Customer")
plt.xticks(rotation=45)
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "cost_per_customer.png",
    dpi=300
)

plt.close()

# =====================================================
# 14. CHART - COST PER 1000 REQUESTS
# =====================================================

plt.figure(figsize=(10, 6))

plt.bar(
    provider_summary["ProviderName"],
    provider_summary["CostPer1000Requests"]
)

plt.title("Cloud Cost per 1,000 API Requests")
plt.xlabel("Cloud Provider")
plt.ylabel("Cost per 1,000 Requests")
plt.grid(axis="y")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "cost_per_1000_requests.png",
    dpi=300
)

plt.close()

# =====================================================
# 15. FINAL VALIDATION
# =====================================================

original_total = daily_billing["DailyCloudCost"].sum()

merged_total = unit_df["DailyCloudCost"].sum()

print("\n========== COST VALIDATION ==========")

print("Original cloud cost:", round(original_total, 2))
print("Merged cloud cost:", round(merged_total, 2))

if not np.isclose(original_total, merged_total):
    raise ValueError("Cloud cost reconciliation failed.")

print("Cloud cost reconciliation: PASSED")

print("\n========== FINAL SUMMARY ==========")

print("Billing records:", len(billing))
print("Daily provider records:", len(unit_df))
print("Providers:", unit_df["ProviderName"].nunique())

print(
    "Total cloud cost:",
    round(unit_df["DailyCloudCost"].sum(), 2)
)

print("\nReports saved at:")
print(OUTPUT_DIR)

print("\n" + "=" * 65)
print("DAY 10 UNIT ECONOMICS ANALYSIS COMPLETED!")
print("=" * 65)
