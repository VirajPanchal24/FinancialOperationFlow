
import pandas as pd
import numpy as np
import duckdb
import matplotlib.pyplot as plt
from pathlib import Path

# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "focus_standardized.parquet"
)

OUTPUT_DIR = BASE_DIR / "analytics" / "daily_trends"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("FINOPSFLOW - DAILY CLOUD COST TRENDS ANALYSIS")
print("=" * 65)

# ==================================================
# 2. LOAD STANDARDIZED DATA
# ==================================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}"
    )

df = pd.read_parquet(INPUT_FILE)

df["ChargePeriodStart"] = pd.to_datetime(
    df["ChargePeriodStart"],
    errors="coerce"
)

df["BilledCost"] = pd.to_numeric(
    df["BilledCost"],
    errors="coerce"
)

df = df.dropna(
    subset=["ChargePeriodStart", "BilledCost", "ProviderName"]
).copy()

df["UsageDate"] = df["ChargePeriodStart"].dt.date

print("\nDataset Loaded Successfully!")
print("Total Records:", len(df))
print("Total Providers:", df["ProviderName"].nunique())

# ==================================================
# 3. DUCKDB CONNECTION
# ==================================================

con = duckdb.connect(database=":memory:")

con.register("billing_data", df)

# ==================================================
# 4. TOTAL DAILY CLOUD COST
# ==================================================

print("\n========== TOTAL DAILY CLOUD COST ==========")

daily_cost = con.execute("""
    SELECT
        UsageDate,
        ROUND(SUM(BilledCost), 2) AS TotalDailyCost
    FROM billing_data
    GROUP BY UsageDate
    ORDER BY UsageDate
""").df()

print(daily_cost.head(10).to_string(index=False))

daily_cost["UsageDate"] = pd.to_datetime(
    daily_cost["UsageDate"]
)

# ==================================================
# 5. DAY-OVER-DAY COST CHANGE
# ==================================================

print("\n========== DAY-OVER-DAY COST CHANGE ==========")

daily_cost["PreviousDayCost"] = (
    daily_cost["TotalDailyCost"].shift(1)
)

daily_cost["CostChange"] = (
    daily_cost["TotalDailyCost"]
    - daily_cost["PreviousDayCost"]
)

daily_cost["CostGrowthPercentage"] = np.where(
    daily_cost["PreviousDayCost"] > 0,
    (
        daily_cost["CostChange"]
        / daily_cost["PreviousDayCost"]
    ) * 100,
    np.nan
)

print(
    daily_cost[
        [
            "UsageDate",
            "TotalDailyCost",
            "PreviousDayCost",
            "CostChange",
            "CostGrowthPercentage"
        ]
    ].head(15).round(2).to_string(index=False)
)

# ==================================================
# 6. SEVEN-DAY MOVING AVERAGE
# ==================================================

print("\n========== 7-DAY MOVING AVERAGE ==========")

daily_cost["MovingAverage7Days"] = (
    daily_cost["TotalDailyCost"]
    .rolling(window=7, min_periods=7)
    .mean()
)

print(
    daily_cost[
        [
            "UsageDate",
            "TotalDailyCost",
            "MovingAverage7Days"
        ]
    ].tail(10).round(2).to_string(index=False)
)

# ==================================================
# 7. PROVIDER-WISE DAILY COST
# ==================================================

print("\n========== PROVIDER-WISE DAILY COST ==========")

provider_daily = con.execute("""
    SELECT
        UsageDate,
        ProviderName,
        ROUND(SUM(BilledCost), 2) AS DailyCost
    FROM billing_data
    GROUP BY UsageDate, ProviderName
    ORDER BY UsageDate, ProviderName
""").df()

provider_daily["UsageDate"] = pd.to_datetime(
    provider_daily["UsageDate"]
)

print(provider_daily.head(15).to_string(index=False))

# ==================================================
# 8. PROVIDER COST PIVOT
# ==================================================

provider_pivot = provider_daily.pivot(
    index="UsageDate",
    columns="ProviderName",
    values="DailyCost"
).fillna(0)

provider_pivot = provider_pivot.reset_index()

print("\n========== PROVIDER COST COMPARISON ==========")
print(provider_pivot.head(10).round(2).to_string(index=False))

# ==================================================
# 9. HIGHEST AND LOWEST SPENDING DAYS
# ==================================================

print("\n========== SPENDING HIGHLIGHTS ==========")

highest_day = daily_cost.loc[
    daily_cost["TotalDailyCost"].idxmax()
]

lowest_day = daily_cost.loc[
    daily_cost["TotalDailyCost"].idxmin()
]

print(
    "Highest Spending Date:",
    highest_day["UsageDate"].date()
)

print(
    "Highest Daily Cost:",
    round(highest_day["TotalDailyCost"], 2)
)

print(
    "Lowest Spending Date:",
    lowest_day["UsageDate"].date()
)

print(
    "Lowest Daily Cost:",
    round(lowest_day["TotalDailyCost"], 2)
)

print(
    "Average Daily Cost:",
    round(daily_cost["TotalDailyCost"].mean(), 2)
)

# ==================================================
# 10. PROVIDER-WISE TOTAL COST
# ==================================================

provider_summary = con.execute("""
    SELECT
        ProviderName,
        ROUND(SUM(BilledCost), 2) AS TotalCost,
        ROUND(AVG(BilledCost), 2) AS AverageRecordCost
    FROM billing_data
    GROUP BY ProviderName
    ORDER BY TotalCost DESC
""").df()

print("\n========== PROVIDER SUMMARY ==========")
print(provider_summary.round(2).to_string(index=False))

# ==================================================
# 11. COST GROWTH INSIGHTS
# ==================================================

print("\n========== COST GROWTH INSIGHTS ==========")

valid_growth = daily_cost.dropna(
    subset=["CostGrowthPercentage"]
)

if not valid_growth.empty:

    highest_growth = valid_growth.loc[
        valid_growth["CostGrowthPercentage"].idxmax()
    ]

    highest_reduction = valid_growth.loc[
        valid_growth["CostGrowthPercentage"].idxmin()
    ]

    print(
        "Highest Daily Growth:",
        round(highest_growth["CostGrowthPercentage"], 2),
        "%"
    )

    print(
        "Date:",
        highest_growth["UsageDate"].date()
    )

    print(
        "Largest Daily Reduction:",
        round(highest_reduction["CostGrowthPercentage"], 2),
        "%"
    )

    print(
        "Date:",
        highest_reduction["UsageDate"].date()
    )

# ==================================================
# 12. EXPORT ANALYTICS REPORTS
# ==================================================

daily_cost.to_csv(
    OUTPUT_DIR / "daily_cost_trends.csv",
    index=False
)

provider_daily.to_csv(
    OUTPUT_DIR / "provider_daily_cost.csv",
    index=False
)

provider_pivot.to_csv(
    OUTPUT_DIR / "provider_cost_comparison.csv",
    index=False
)

provider_summary.to_csv(
    OUTPUT_DIR / "provider_cost_summary.csv",
    index=False
)

print("\nCSV REPORTS EXPORTED SUCCESSFULLY!")

# ==================================================
# 13. VISUALIZATION - DAILY COST TREND
# ==================================================

plt.figure(figsize=(13, 6))

plt.plot(
    daily_cost["UsageDate"],
    daily_cost["TotalDailyCost"],
    marker="o",
    label="Daily Cloud Cost"
)

plt.plot(
    daily_cost["UsageDate"],
    daily_cost["MovingAverage7Days"],
    linestyle="--",
    label="7-Day Moving Average"
)

plt.title("FinOpsFlow - Daily Cloud Cost Trend")
plt.xlabel("Date")
plt.ylabel("Cloud Cost")
plt.xticks(rotation=45)
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "daily_cloud_cost_trend.png",
    dpi=300
)

plt.close()

# ==================================================
# 14. VISUALIZATION - PROVIDER COMPARISON
# ==================================================

plt.figure(figsize=(13, 6))

for provider in ["AWS", "Azure", "GCP"]:

    if provider in provider_pivot.columns:

        plt.plot(
            provider_pivot["UsageDate"],
            provider_pivot[provider],
            marker=".",
            label=provider
        )

plt.title("Daily Cloud Cost Comparison by Provider")
plt.xlabel("Date")
plt.ylabel("Daily Cost")
plt.xticks(rotation=45)
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "provider_daily_cost_comparison.png",
    dpi=300
)

plt.close()

# ==================================================
# 15. SAVE PARQUET OUTPUT
# ==================================================

daily_cost.to_parquet(
    OUTPUT_DIR / "daily_cost_trends.parquet",
    engine="pyarrow",
    compression="snappy",
    index=False
)

# ==================================================
# 16. FINAL SUMMARY
# ==================================================

print("\n========== FINAL SUMMARY ==========")

print("Total Billing Records:", len(df))
print("Number of Billing Days:", len(daily_cost))

print(
    "Total Cloud Spending:",
    round(daily_cost["TotalDailyCost"].sum(), 2)
)

print(
    "Average Daily Spending:",
    round(daily_cost["TotalDailyCost"].mean(), 2)
)

print("\nOutput Folder:")
print(OUTPUT_DIR)

con.close()

print("\n" + "=" * 65)
print("DAY 8 DAILY COST ANALYSIS COMPLETED SUCCESSFULLY!")
print("=" * 65)
