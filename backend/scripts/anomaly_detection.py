
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "focus_standardized.parquet"
)

OUTPUT_DIR = BASE_DIR / "analytics" / "anomaly_detection"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("FINOPSFLOW - CLOUD COST ANOMALY DETECTION")
print("=" * 65)

# ============================================================
# 2. LOAD STANDARDIZED BILLING DATA
# ============================================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}"
    )

df = pd.read_parquet(INPUT_FILE)

required_columns = [
    "ProviderName",
    "ChargePeriodStart",
    "BilledCost",
    "BillingCurrency"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

df["ChargePeriodStart"] = pd.to_datetime(
    df["ChargePeriodStart"],
    errors="coerce"
)

df["BilledCost"] = pd.to_numeric(
    df["BilledCost"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "ProviderName",
        "ChargePeriodStart",
        "BilledCost",
        "BillingCurrency"
    ]
).copy()

df["UsageDate"] = df["ChargePeriodStart"].dt.normalize()

print("\nBilling data loaded successfully.")
print("Total billing records:", len(df))
print("Providers:", df["ProviderName"].nunique())

# ============================================================
# 3. AGGREGATE DAILY CLOUD COST
# ============================================================

daily_cost = (
    df.groupby(
        ["UsageDate", "ProviderName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        DailyCost=("BilledCost", "sum"),
        BillingRecords=("BilledCost", "size")
    )
    .sort_values(
        ["ProviderName", "BillingCurrency", "UsageDate"]
    )
    .reset_index(drop=True)
)

print("\n========== DAILY COST DATA ==========")

print(
    daily_cost.head(10).to_string(
        index=False,
        formatters={
            "DailyCost": "{:.2f}".format
        }
    )
)

# ============================================================
# 4. STATISTICAL ANALYSIS
# ============================================================

group_columns = ["ProviderName", "BillingCurrency"]


# Calculate average daily cost for each provider
daily_cost["AverageCost"] = (
    daily_cost.groupby(group_columns)["DailyCost"]
    .transform("mean")
)

# Calculate sample standard deviation
daily_cost["StandardDeviation"] = (
    daily_cost.groupby(group_columns)["DailyCost"]
    .transform("std")
)

# Calculate population standard deviation
daily_cost["PopulationStdDev"] = (
    daily_cost.groupby(group_columns)["DailyCost"]
    .transform(lambda x: x.std(ddof=0))
)

# Calculate Z-Score safely
daily_cost["ZScore"] = np.where(
    daily_cost["PopulationStdDev"] > 0,
    (
        daily_cost["DailyCost"] - daily_cost["AverageCost"]
    ) / daily_cost["PopulationStdDev"],
    0
)


# ============================================================
# 5. ROLLING BASELINE
# ============================================================
# Compare each day with the previous 7 days.
# shift(1) prevents today's cost from entering its own baseline.

daily_cost["Previous7DayAverage"] = (
    daily_cost.groupby(group_columns)["DailyCost"]
    .transform(
        lambda x: x.shift(1).rolling(
            window=7,
            min_periods=7
        ).mean()
    )
)

daily_cost["Previous7DayStdDev"] = (
    daily_cost.groupby(group_columns)["DailyCost"]
    .transform(
        lambda x: x.shift(1).rolling(
            window=7,
            min_periods=7
        ).std(ddof=0)
    )
)

daily_cost["RollingZScore"] = np.where(
    daily_cost["Previous7DayStdDev"] > 0,
    (
        daily_cost["DailyCost"]
        - daily_cost["Previous7DayAverage"]
    ) / daily_cost["Previous7DayStdDev"],
    np.nan
)

# ============================================================
# 6. DETECT ANOMALIES
# ============================================================

# Main detection:
# Absolute global Z-Score >= 2
#
# Additional detection:
# Rolling Z-Score >= 2 for an unusually high cost.
#
# These are statistical alerts, not proof of a billing error.

daily_cost["AnomalyDetected"] = (
    (daily_cost["ZScore"].abs() >= 2)
    |
    (daily_cost["RollingZScore"] >= 2)
)

daily_cost["AnomalyType"] = np.select(
    [
        daily_cost["AnomalyDetected"]
        & (daily_cost["DailyCost"] > daily_cost["AverageCost"]),

        daily_cost["AnomalyDetected"]
        & (daily_cost["DailyCost"] < daily_cost["AverageCost"])
    ],
    [
        "High Cost Anomaly",
        "Low Cost Anomaly"
    ],
    default="Normal"
)

# ============================================================
# 7. ANOMALY SEVERITY
# ============================================================

score_for_severity = daily_cost["ZScore"].abs()

daily_cost["Severity"] = np.select(
    [
        daily_cost["AnomalyDetected"]
        & (score_for_severity >= 3),

        daily_cost["AnomalyDetected"]
    ],
    [
        "High",
        "Medium"
    ],
    default="Normal"
)

# ============================================================
# 8. DISPLAY DETECTED ANOMALIES
# ============================================================

anomalies = daily_cost[
    daily_cost["AnomalyDetected"]
].copy()

print("\n========== DETECTED ANOMALIES ==========")

if anomalies.empty:
    print("No anomalies detected.")
else:
    print(
        anomalies[
            [
                "UsageDate",
                "ProviderName",
                "DailyCost",
                "AverageCost",
                "StandardDeviation",
                "ZScore",
                "RollingZScore",
                "AnomalyType",
                "Severity"
            ]
        ].round(2).to_string(index=False)
    )

# ============================================================
# 9. PROVIDER-WISE ANOMALY SUMMARY
# ============================================================

provider_summary = (
    daily_cost.groupby(
        ["ProviderName", "BillingCurrency"],
        as_index=False
    )
    .agg(
        TotalDays=("UsageDate", "count"),
        AverageDailyCost=("DailyCost", "mean"),
        HighestDailyCost=("DailyCost", "max"),
        TotalAnomalies=("AnomalyDetected", "sum")
    )
)

provider_summary["AverageDailyCost"] = (
    provider_summary["AverageDailyCost"].round(2)
)

provider_summary["HighestDailyCost"] = (
    provider_summary["HighestDailyCost"].round(2)
)

print("\n========== PROVIDER ANOMALY SUMMARY ==========")

print(provider_summary.to_string(index=False))

# ============================================================
# 10. HIGH SEVERITY ANOMALIES
# ============================================================

high_severity = daily_cost[
    daily_cost["Severity"] == "High"
].copy()

print("\n========== HIGH SEVERITY ANOMALIES ==========")

if high_severity.empty:
    print("No high-severity anomalies detected.")
else:
    print(
        high_severity[
            [
                "UsageDate",
                "ProviderName",
                "DailyCost",
                "ZScore",
                "Severity"
            ]
        ].round(2).to_string(index=False)
    )

# ============================================================
# 11. EXPORT CSV REPORTS
# ============================================================

daily_cost.to_csv(
    OUTPUT_DIR / "daily_anomaly_analysis.csv",
    index=False
)

anomalies.to_csv(
    OUTPUT_DIR / "detected_anomalies.csv",
    index=False
)

provider_summary.to_csv(
    OUTPUT_DIR / "provider_anomaly_summary.csv",
    index=False
)

high_severity.to_csv(
    OUTPUT_DIR / "high_severity_anomalies.csv",
    index=False
)

# ============================================================
# 12. EXPORT PARQUET DATASET
# ============================================================

daily_cost.to_parquet(
    OUTPUT_DIR / "daily_anomaly_analysis.parquet",
    engine="pyarrow",
    compression="snappy",
    index=False
)

# ============================================================
# 13. VISUALIZATION - DAILY COST AND ANOMALIES
# ============================================================

for provider in sorted(daily_cost["ProviderName"].unique()):

    provider_data = daily_cost[
        daily_cost["ProviderName"] == provider
    ].sort_values("UsageDate")

    provider_anomalies = provider_data[
        provider_data["AnomalyDetected"]
    ]

    plt.figure(figsize=(13, 6))

    plt.plot(
        provider_data["UsageDate"],
        provider_data["DailyCost"],
        marker=".",
        label="Daily Cloud Cost"
    )

    plt.plot(
        provider_data["UsageDate"],
        provider_data["AverageCost"],
        linestyle="--",
        label="Average Cost"
    )

    if not provider_anomalies.empty:

        plt.scatter(
            provider_anomalies["UsageDate"],
            provider_anomalies["DailyCost"],
            marker="x",
            s=100,
            label="Detected Anomaly"
        )

    plt.title(
        f"{provider} - Cloud Cost Anomaly Detection"
    )

    plt.xlabel("Date")
    plt.ylabel("Daily Cost")
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    chart_path = (
        OUTPUT_DIR
        / f"{provider.lower()}_anomaly_chart.png"
    )

    plt.savefig(
        chart_path,
        dpi=300
    )

    plt.close()

    print("\nChart saved:", chart_path.name)

# ============================================================
# 14. FINAL VALIDATION
# ============================================================

print("\n========== FINAL VALIDATION ==========")

print("Daily records:", len(daily_cost))

print("Detected anomalies:", len(anomalies))

print("High severity anomalies:", len(high_severity))

print(
    "Total cloud cost:",
    round(daily_cost["DailyCost"].sum(), 2)
)

print(
    "Provider count:",
    daily_cost["ProviderName"].nunique()
)

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\n" + "=" * 65)
print("DAY 11 ANOMALY DETECTION COMPLETED!")
print("=" * 65)
