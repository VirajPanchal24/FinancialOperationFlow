from pathlib import Path
import pandas as pd

# ============================================================
# FINOPSFLOW - WEEK 2 INTEGRATION AND REVIEW
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]
ANALYTICS_DIR = ROOT_DIR / "backend" / "analytics"
OUTPUT_DIR = ANALYTICS_DIR / "integration"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Expected Week 2 outputs
FILES = {
    "daily_trends": ANALYTICS_DIR / "daily_trends" / "daily_cost_trends.csv",
    "provider_daily_cost": ANALYTICS_DIR / "daily_trends" / "provider_daily_cost.csv",
    "allocation": ANALYTICS_DIR / "cost_allocation" / "allocated_cloud_billing.parquet",
    "provider_allocation": ANALYTICS_DIR / "cost_allocation" / "provider_allocation.csv",
    "unit_economics": ANALYTICS_DIR / "unit_economics" / "daily_unit_economics.csv",
    "anomaly": ANALYTICS_DIR / "anomaly_detection" / "daily_anomaly_analysis.csv",
    "detected_anomalies": ANALYTICS_DIR / "anomaly_detection" / "detected_anomalies.csv",
    "forecast": ANALYTICS_DIR / "forecasting" / "30_day_cost_forecast.csv",
    "optimization": ANALYTICS_DIR / "optimization" / "optimization_recommendations.csv",
}

DATE_COLUMNS = [
    "UsageDate",
    "Date",
    "ChargePeriodStart",
    "UsageStartDate",
    "UsageStartTime",
]

PROVIDER_COLUMNS = ["ProviderName", "Provider", "CloudProvider"]

COST_COLUMNS = [
    "BilledCost",
    "DailyCost",
    "TotalCost",
    "Cost",
    "ForecastCost",
    "PredictedCost",
]

# ------------------------------------------------------------
# 1. Load an output file safely
# ------------------------------------------------------------

def load_file(path):
    if not path.exists():
        return None

    try:
        if path.suffix.lower() == ".parquet":
            return pd.read_parquet(path)

        return pd.read_csv(path)

    except Exception as error:
        print(f"Could not read {path.name}: {error}")
        return None


# ------------------------------------------------------------
# 2. Find date and provider columns
# ------------------------------------------------------------

def find_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column
    return None


def prepare_join_data(df):
    """Standardize date/provider join keys without changing source files."""

    result = df.copy()

    date_col = find_column(result, DATE_COLUMNS)
    provider_col = find_column(result, PROVIDER_COLUMNS)

    if date_col is None:
        return None, None

    result["_IntegrationDate"] = pd.to_datetime(
        result[date_col], errors="coerce"
    ).dt.strftime("%Y-%m-%d")

    keys = ["_IntegrationDate"]

    if provider_col is not None:
        result["_IntegrationProvider"] = (
            result[provider_col].astype(str).str.strip().str.lower()
        )
        keys.append("_IntegrationProvider")

    result = result.dropna(subset=["_IntegrationDate"])

    return result, keys


# ------------------------------------------------------------
# 3. Audit all expected outputs
# ------------------------------------------------------------

print("=" * 65)
print("FINOPSFLOW - WEEK 2 INTEGRATION AND REVIEW")
print("=" * 65)

audit_rows = []
loaded_data = {}

for module_name, file_path in FILES.items():
    df = load_file(file_path)

    if df is None:
        status = "MISSING OR COULD NOT READ"
        rows = 0
        columns = 0
        missing_values = 0
    else:
        status = "AVAILABLE"
        rows = len(df)
        columns = len(df.columns)
        missing_values = int(df.isna().sum().sum())
        loaded_data[module_name] = df

    audit_rows.append({
        "Module": module_name,
        "FileName": file_path.name,
        "Status": status,
        "Rows": rows,
        "Columns": columns,
        "MissingValues": missing_values,
    })

    print(
        f"{module_name:22} | {status:25} | "
        f"Rows: {rows:6} | Columns: {columns:3}"
    )

audit_df = pd.DataFrame(audit_rows)
audit_path = OUTPUT_DIR / "week2_integration_report.csv"
audit_df.to_csv(audit_path, index=False)


# ------------------------------------------------------------
# 4. Create a dashboard-ready daily dataset
# ------------------------------------------------------------

# Prefer provider-level daily costs as the base dataset.
base_name = (
    "provider_daily_cost"
    if "provider_daily_cost" in loaded_data
    else "daily_trends"
)

if base_name in loaded_data:
    base_df, base_keys = prepare_join_data(loaded_data[base_name])

    if base_df is not None:
        dashboard_df = base_df.copy()

        # Add other datasets only when their join keys are compatible.
        for module_name in ["unit_economics", "anomaly"]:
            if module_name not in loaded_data:
                continue

            other_df, other_keys = prepare_join_data(
                loaded_data[module_name]
            )

            if other_df is None or other_keys != base_keys:
                print(
                    f"Skipping {module_name} from daily merge: "
                    "date/provider keys are not compatible."
                )
                continue

            # Avoid accidental many-to-many joins.
            if other_df.duplicated(subset=base_keys).any():
                print(
                    f"Skipping {module_name} from daily merge: "
                    "duplicate date/provider keys found."
                )
                continue

            # Do not add duplicate key columns or columns already present.
            extra_columns = [
                column for column in other_df.columns
                if column not in base_keys
                and column not in dashboard_df.columns
            ]

            if not extra_columns:
                continue

            dashboard_df = dashboard_df.merge(
                other_df[base_keys + extra_columns],
                on=base_keys,
                how="left",
                validate="many_to_one",
            )

        dashboard_df = dashboard_df.drop(
            columns=["_IntegrationDate", "_IntegrationProvider"],
            errors="ignore",
        )

        dashboard_path = OUTPUT_DIR / "dashboard_ready_daily_summary.csv"
        dashboard_df.to_csv(dashboard_path, index=False)

        print("\nDashboard-ready daily dataset created.")
        print(f"Rows: {len(dashboard_df)}")
    else:
        print("\nCould not identify a usable date column in daily cost data.")
else:
    print("\nDashboard-ready dataset not created: daily cost data is missing.")


# ------------------------------------------------------------
# 5A. Create a Week 2 KPI and file summary
# ------------------------------------------------------------

kpi_rows = []

for module_name, df in loaded_data.items():
    cost_col = find_column(df, COST_COLUMNS)

    total_cost = None
    if cost_col is not None:
        numeric_cost = pd.to_numeric(df[cost_col], errors="coerce")
        total_cost = round(numeric_cost.sum(), 2)

    kpi_rows.append({
        "Module": module_name,
        "RecordCount": len(df),
        "CostColumnFound": cost_col if cost_col else "Not identified",
        "CostTotal": total_cost,
    })

kpi_df = pd.DataFrame(kpi_rows)
kpi_path = OUTPUT_DIR / "week2_kpi_summary.csv"
kpi_df.to_csv(kpi_path, index=False)


# ------------------------------------------------------------
# 5B. Check cost reconciliation after allocation
# ------------------------------------------------------------

standardized_path = (
    ROOT_DIR
    / "backend"
    / "data"
    / "processed"
    / "combined"
    / "focus_standardized.parquet"
)

allocated_path = FILES["allocation"]

reconciliation_rows = []

if standardized_path.exists() and allocated_path.exists():
    original_df = pd.read_parquet(standardized_path)
    allocated_df = pd.read_parquet(allocated_path)

    if "BilledCost" in original_df.columns and "BilledCost" in allocated_df.columns:
        original_total = pd.to_numeric(
            original_df["BilledCost"], errors="coerce"
        ).sum()

        allocated_total = pd.to_numeric(
            allocated_df["BilledCost"], errors="coerce"
        ).sum()

        difference = allocated_total - original_total

        reconciliation_rows.append({
            "OriginalTotalCost": round(original_total, 2),
            "AllocatedTotalCost": round(allocated_total, 2),
            "Difference": round(difference, 2),
            "Status": (
                "PASSED"
                if abs(difference) < 0.01
                else "CHECK REQUIRED"
            ),
        })

        print("\nCost reconciliation:")
        print(f"Original cost  : {original_total:.2f}")
        print(f"Allocated cost : {allocated_total:.2f}")
        print(f"Difference     : {difference:.2f}")
    else:
        reconciliation_rows.append({
            "OriginalTotalCost": None,
            "AllocatedTotalCost": None,
            "Difference": None,
            "Status": "BilledCost column missing",
        })
else:
    reconciliation_rows.append({
        "OriginalTotalCost": None,
        "AllocatedTotalCost": None,
        "Difference": None,
        "Status": "Required Parquet file missing",
    })

pd.DataFrame(reconciliation_rows).to_csv(
    OUTPUT_DIR / "cost_reconciliation.csv",
    index=False,
)


# ------------------------------------------------------------
# 6. Final integration status
# ------------------------------------------------------------

available_count = sum(
    1 for row in audit_rows if row["Status"] == "AVAILABLE"
)

missing_count = len(FILES) - available_count

print("\n" + "=" * 65)
print("WEEK 2 INTEGRATION SUMMARY")
print("=" * 65)

print(f"Expected output files : {len(FILES)}")
print(f"Available files       : {available_count}")
print(f"Missing/unreadable    : {missing_count}")

print("\nGenerated integration files:")
print(f"1. {audit_path}")
print(f"2. {kpi_path}")

if (OUTPUT_DIR / "dashboard_ready_daily_summary.csv").exists():
    print(f"3. {OUTPUT_DIR / 'dashboard_ready_daily_summary.csv'}")

if missing_count == 0:
    print("\nAll expected files are available.")
else:
    print("\nSome files are missing. Review the integration report.")

print("\nDay 14 integration review finished.")
print("=" * 65)