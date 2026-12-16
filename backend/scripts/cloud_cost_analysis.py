
import duckdb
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
    / "focus_standardized.parquet"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "cloud_cost_analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("FINOPSFLOW - CLOUD COST ANALYTICS USING DUCKDB")
print("=" * 65)

# ==========================================
# 2. CHECK INPUT FILE
# ==========================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Standardized dataset not found: {INPUT_FILE}"
    )

# ==========================================
# 3. CREATE DUCKDB CONNECTION
# ==========================================

con = duckdb.connect(database=":memory:")

# ==========================================
# 4. LOAD PARQUET DATA
# ==========================================

parquet_path = INPUT_FILE.as_posix().replace("'", "''")

con.execute(f"""
    CREATE VIEW cloud_billing AS
    SELECT *
    FROM read_parquet('{parquet_path}')
""")

print("\nDataset Loaded Successfully!")

# ==========================================
# 5. DATASET OVERVIEW
# ==========================================

print("\n========== DATASET OVERVIEW ==========")

overview = con.execute("""
    SELECT
        COUNT(*) AS total_records,
        COUNT(DISTINCT ProviderName) AS total_providers,
        COUNT(DISTINCT ResourceId) AS total_resources,
        ROUND(SUM(BilledCost), 2) AS total_cloud_cost
    FROM cloud_billing
""").df()

print(overview.to_string(index=False))

# ==========================================
# 6. PROVIDER-WISE COST ANALYSIS
# ==========================================

print("\n========== PROVIDER-WISE COST ==========")

provider_cost = con.execute("""
    SELECT
        ProviderName,
        COUNT(*) AS total_records,
        ROUND(SUM(BilledCost), 2) AS total_cost,
        ROUND(AVG(BilledCost), 2) AS average_cost
    FROM cloud_billing
    GROUP BY ProviderName
    ORDER BY total_cost DESC
""").df()

print(provider_cost.to_string(index=False))

provider_cost.to_csv(
    OUTPUT_DIR / "provider_cost_summary.csv",
    index=False
)

# ==========================================
# 7. SERVICE-WISE COST ANALYSIS
# ==========================================

print("\n========== SERVICE-WISE COST ==========")

service_cost = con.execute("""
    SELECT
        ProviderName,
        ServiceName,
        ROUND(SUM(BilledCost), 2) AS total_cost
    FROM cloud_billing
    GROUP BY ProviderName, ServiceName
    ORDER BY total_cost DESC
""").df()

print(service_cost.head(15).to_string(index=False))

service_cost.to_csv(
    OUTPUT_DIR / "service_cost_summary.csv",
    index=False
)

# ==========================================
# 8. REGION-WISE COST ANALYSIS
# ==========================================

print("\n========== REGION-WISE COST ==========")

region_cost = con.execute("""
    SELECT
        RegionId,
        ROUND(SUM(BilledCost), 2) AS total_cost
    FROM cloud_billing
    GROUP BY RegionId
    ORDER BY total_cost DESC
""").df()

print(region_cost.to_string(index=False))

region_cost.to_csv(
    OUTPUT_DIR / "region_cost_summary.csv",
    index=False
)

# ==========================================
# 9. DAILY COST ANALYSIS
# ==========================================

print("\n========== DAILY CLOUD COST ==========")

daily_cost = con.execute("""
    SELECT
        CAST(ChargePeriodStart AS DATE) AS usage_date,
        ProviderName,
        ROUND(SUM(BilledCost), 2) AS daily_cost
    FROM cloud_billing
    GROUP BY usage_date, ProviderName
    ORDER BY usage_date, ProviderName
""").df()

print(daily_cost.head(15).to_string(index=False))

daily_cost.to_csv(
    OUTPUT_DIR / "daily_cost_summary.csv",
    index=False
)

# ==========================================
# 10. MONTHLY COST ANALYSIS
# ==========================================

print("\n========== MONTHLY CLOUD COST ==========")

monthly_cost = con.execute("""
    SELECT
        STRFTIME(
            CAST(ChargePeriodStart AS DATE),
            '%Y-%m'
        ) AS billing_month,
        ProviderName,
        ROUND(SUM(BilledCost), 2) AS monthly_cost
    FROM cloud_billing
    GROUP BY billing_month, ProviderName
    ORDER BY billing_month, ProviderName
""").df()

print(monthly_cost.to_string(index=False))

monthly_cost.to_csv(
    OUTPUT_DIR / "monthly_cost_summary.csv",
    index=False
)

# ==========================================
# 11. TOP 10 EXPENSIVE RESOURCES
# ==========================================

print("\n========== TOP 10 EXPENSIVE RESOURCES ==========")

top_resources = con.execute("""
    SELECT
        ProviderName,
        ResourceId,
        ServiceName,
        RegionId,
        ROUND(SUM(BilledCost), 2) AS total_cost
    FROM cloud_billing
    GROUP BY
        ProviderName,
        ResourceId,
        ServiceName,
        RegionId
    ORDER BY total_cost DESC
    LIMIT 10
""").df()

print(top_resources.to_string(index=False))

top_resources.to_csv(
    OUTPUT_DIR / "top_10_resources.csv",
    index=False
)

# ==========================================
# 12. PROVIDER-WISE USAGE ANALYSIS
# ==========================================

print("\n========== PROVIDER-WISE USAGE ==========")

usage_summary = con.execute("""
    SELECT
        ProviderName,
        ROUND(SUM(ConsumedQuantity), 2) AS total_usage,
        ROUND(AVG(ConsumedQuantity), 2) AS average_usage
    FROM cloud_billing
    GROUP BY ProviderName
    ORDER BY total_usage DESC
""").df()

print(usage_summary.to_string(index=False))

usage_summary.to_csv(
    OUTPUT_DIR / "provider_usage_summary.csv",
    index=False
)

# ==========================================
# 13. PROVIDER COST PERCENTAGE
# ==========================================

print("\n========== COST CONTRIBUTION ==========")

cost_contribution = con.execute("""
    SELECT
        ProviderName,
        ROUND(SUM(BilledCost), 2) AS total_cost,
        ROUND(
            SUM(BilledCost) * 100.0 /
            SUM(SUM(BilledCost)) OVER (),
            2
        ) AS cost_percentage
    FROM cloud_billing
    GROUP BY ProviderName
    ORDER BY total_cost DESC
""").df()

print(cost_contribution.to_string(index=False))

cost_contribution.to_csv(
    OUTPUT_DIR / "cost_contribution.csv",
    index=False
)

# ==========================================
# 14. FINAL VERIFICATION
# ==========================================

print("\n========== FINAL VERIFICATION ==========")

print("Total Records:", len(con.execute(
    "SELECT * FROM cloud_billing"
).fetchall()))

print("Analysis Files Saved:", len(list(OUTPUT_DIR.glob("*.csv"))))

print("\nOutput Folder:", OUTPUT_DIR)

con.close()

print("\n" + "=" * 65)
print("DAY 6 CLOUD COST ANALYSIS COMPLETED!")
print("=" * 65)
