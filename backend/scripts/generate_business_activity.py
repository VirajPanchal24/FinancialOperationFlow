
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

BILLING_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "focus_standardized.parquet"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "business_activity.csv"
)

print("=" * 60)
print("FINOPSFLOW - BUSINESS ACTIVITY DATA GENERATION")
print("=" * 60)

# ==========================================
# 2. CHECK BILLING DATA
# ==========================================

if not BILLING_FILE.exists():
    raise FileNotFoundError(
        f"Billing dataset not found: {BILLING_FILE}"
    )

billing = pd.read_parquet(BILLING_FILE)

billing["ChargePeriodStart"] = pd.to_datetime(
    billing["ChargePeriodStart"],
    errors="coerce"
)

billing = billing.dropna(
    subset=["ChargePeriodStart", "ProviderName"]
)

# ==========================================
# 3. PRESERVE EXISTING ACTIVITY DATA
# ==========================================

if OUTPUT_FILE.exists():
    print("\nBusiness activity file already exists.")
    print("Existing file will not be overwritten.")
    print("Review or edit it manually if required.")
    raise SystemExit(0)

# ==========================================
# 4. GET BILLING DATES AND PROVIDERS
# ==========================================

date_provider = (
    billing[["ChargePeriodStart", "ProviderName"]]
    .assign(
        UsageDate=lambda x: x["ChargePeriodStart"].dt.strftime(
            "%Y-%m-%d"
        )
    )
    [["UsageDate", "ProviderName"]]
    .drop_duplicates()
    .sort_values(["UsageDate", "ProviderName"])
    .reset_index(drop=True)
)

# ==========================================
# 5. GENERATE SYNTHETIC BUSINESS ACTIVITY
# ==========================================

rng = np.random.default_rng(42)

base_customers = {
    "AWS": 1200,
    "Azure": 900,
    "GCP": 700
}

records = []

for row in date_provider.itertuples(index=False):

    provider = row.ProviderName

    if provider not in base_customers:
        raise ValueError(
            f"Unexpected provider found: {provider}"
        )

    active_customers = int(
        base_customers[provider]
        * rng.uniform(0.90, 1.10)
    )

    transactions = int(
        active_customers
        * rng.integers(8, 17)
    )

    api_requests = int(
        transactions
        * rng.integers(20, 51)
    )

    records.append({
        "UsageDate": row.UsageDate,
        "ProviderName": provider,
        "ActiveCustomers": active_customers,
        "Transactions": transactions,
        "APIRequests": api_requests
    })

activity = pd.DataFrame(records)

# ==========================================
# 6. SAVE BUSINESS ACTIVITY DATA
# ==========================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

activity.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# 7. DISPLAY RESULTS
# ==========================================

print("\nBusiness activity data generated!")

print("\nTotal Records:", len(activity))

print("\nSample Data:")
print(activity.head(10).to_string(index=False))

print("\nProvider-wise activity records:")
print(
    activity.groupby("ProviderName").size()
)

print("\nSaved File:")
print(OUTPUT_FILE)

print("\n" + "=" * 60)
print("BUSINESS ACTIVITY GENERATION COMPLETED!")
print("=" * 60)
