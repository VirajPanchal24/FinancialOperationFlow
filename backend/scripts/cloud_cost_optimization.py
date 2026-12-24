
from pathlib import Path
import sys

import duckdb
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# FINOPSFLOW - CLOUD COST OPTIMIZATION INSIGHTS
# Day 13
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

BILLING_FILE = (
    BASE_DIR
    / "backend"
    / "data"
    / "processed"
    / "combined"
    / "focus_standardized.parquet"
)

ALLOCATION_FILE = (
    BASE_DIR
    / "backend"
    / "analytics"
    / "cost_allocation"
    / "allocated_cloud_billing.parquet"
)

OUTPUT_DIR = (
    BASE_DIR
    / "backend"
    / "analytics"
    / "optimization"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Illustrative savings assumptions.
# These are scenarios, NOT verified savings.
SAVINGS_RATES = {
    "Compute": 0.15,
    "Storage": 0.10,
    "Network": 0.08,
    "Database": 0.10,
    "Other": 0.05,
}

TOP_RESOURCE_COUNT = 10


# ============================================================
# 1. LOAD AND VALIDATE DATA
# ============================================================

def load_billing_data():

    if not BILLING_FILE.exists():
        raise FileNotFoundError(
            f"Billing file not found: {BILLING_FILE}"
        )

    df = pd.read_parquet(BILLING_FILE)

    required_columns = [
        "ProviderName",
        "ServiceName",
        "ResourceId",
        "BillingAccountId",
        "BilledCost",
        "BillingCurrency",
        "ChargePeriodStart",
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required billing columns: {missing}"
        )

    df["BilledCost"] = pd.to_numeric(
        df["BilledCost"],
        errors="coerce"
    )

    df["ChargePeriodStart"] = pd.to_datetime(
        df["ChargePeriodStart"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "ProviderName",
            "ServiceName",
            "ResourceId",
            "BilledCost",
            "BillingCurrency",
            "ChargePeriodStart",
        ]
    ).copy()

    if df.empty:
        raise ValueError("No valid billing records found.")

    if (df["BilledCost"] < 0).any():
        raise ValueError(
            "Negative billing costs found. Clean the data first."
        )

    # Keep text columns consistent.
    for col in [
        "ProviderName",
        "ServiceName",
        "ResourceId",
        "BillingAccountId",
        "BillingCurrency",
    ]:
        df[col] = df[col].fillna("Unknown").astype(str)

    print("\nBilling data loaded successfully.")
    print(f"Total billing records: {len(df)}")
    print(
        "Providers:",
        ", ".join(sorted(df["ProviderName"].unique()))
    )

    return df


# ============================================================
# 2. LOAD OPTIONAL COST ALLOCATION DATA
# ============================================================

def load_allocation_data():

    if not ALLOCATION_FILE.exists():
        print(
            "\nAllocation file not found. "
            "Department and project reports will be skipped."
        )
        return None

    allocation = pd.read_parquet(ALLOCATION_FILE)

    required = [
        "ProviderName",
        "ResourceId",
        "BilledCost",
    ]

    missing = [
        col for col in required
        if col not in allocation.columns
    ]

    if missing:
        print(
            "\nAllocation file is missing columns:",
            missing
        )
        print("Skipping department/project analysis.")
        return None

    allocation["BilledCost"] = pd.to_numeric(
        allocation["BilledCost"],
        errors="coerce"
    )

    allocation = allocation.dropna(
        subset=["ProviderName", "ResourceId", "BilledCost"]
    ).copy()

    print(
        "\nCost allocation data loaded successfully."
    )

    return allocation


# ============================================================
# 3. RUN SQL ANALYSIS USING DUCKDB
# ============================================================

def run_cost_analysis(df):

    con = duckdb.connect(database=":memory:")

    con.register("billing", df)

    provider_cost = con.execute("""
        SELECT
            ProviderName,
            BillingCurrency,
            ROUND(SUM(BilledCost), 2) AS TotalCost,
            COUNT(*) AS BillingRecords
        FROM billing
        GROUP BY ProviderName, BillingCurrency
        ORDER BY TotalCost DESC
    """).df()

    service_cost = con.execute("""
        SELECT
            ProviderName,
            ServiceName,
            BillingCurrency,
            ROUND(SUM(BilledCost), 2) AS TotalCost,
            COUNT(*) AS BillingRecords
        FROM billing
        GROUP BY
            ProviderName,
            ServiceName,
            BillingCurrency
        ORDER BY TotalCost DESC
    """).df()

    resource_cost = con.execute("""
        SELECT
            ProviderName,
            BillingAccountId,
            ServiceName,
            ResourceId,
            BillingCurrency,
            ROUND(SUM(BilledCost), 2) AS TotalCost,
            COUNT(*) AS BillingRecords
        FROM billing
        GROUP BY
            ProviderName,
            BillingAccountId,
            ServiceName,
            ResourceId,
            BillingCurrency
        ORDER BY TotalCost DESC
    """).df()

    con.close()

    return provider_cost, service_cost, resource_cost


# ============================================================
# 4. IDENTIFY EXPENSIVE SERVICES
# ============================================================

def identify_expensive_services(service_cost):

    result = service_cost.copy()

    result["CostContributionPercent"] = (
        result.groupby(
            ["ProviderName", "BillingCurrency"]
        )["TotalCost"]
        .transform(
            lambda x: (
                x / x.sum() * 100
                if x.sum() > 0
                else 0
            )
        )
    )

    result["CostRank"] = (
        result.groupby(
            ["ProviderName", "BillingCurrency"]
        )["TotalCost"]
        .rank(
            method="dense",
            ascending=False
        )
        .astype(int)
    )

    result["OptimizationPriority"] = np.select(
        [
            result["CostRank"] <= 2,
            result["CostContributionPercent"] >= 20,
        ],
        [
            "High",
            "Medium",
        ],
        default="Low"
    )

    return result.sort_values(
        ["ProviderName", "TotalCost"],
        ascending=[True, False]
    )


# ============================================================
# 5. IDENTIFY HIGH-COST RESOURCES
# ============================================================

def identify_high_cost_resources(resource_cost):

    result = resource_cost.copy()

    # Calculate the 90th percentile separately
    # for each provider and currency.
    result["HighCostThreshold"] = (
        result.groupby(
            ["ProviderName", "BillingCurrency"]
        )["TotalCost"]
        .transform(
            lambda x: x.quantile(0.90)
        )
    )

    result["CostContributionPercent"] = (
        result.groupby(
            ["ProviderName", "BillingCurrency"]
        )["TotalCost"]
        .transform(
            lambda x: (
                x / x.sum() * 100
                if x.sum() > 0
                else 0
            )
        )
    )

    result["OptimizationPriority"] = np.where(
        result["TotalCost"] >= result["HighCostThreshold"],
        "High",
        "Review"
    )

    result = result.sort_values(
        "TotalCost",
        ascending=False
    )

    return result.groupby(
        ["ProviderName", "BillingCurrency"],
        group_keys=False
    ).head(TOP_RESOURCE_COUNT)


# ============================================================
# 6. CLASSIFY SERVICES
# ============================================================

def classify_service(service_name):

    name = str(service_name).lower()

    if any(
        word in name
        for word in [
            "ec2", "compute", "virtual machine",
            "vm", "container", "kubernetes"
        ]
    ):
        return "Compute"

    if any(
        word in name
        for word in [
            "s3", "storage", "disk", "blob",
            "backup", "object storage"
        ]
    ):
        return "Storage"

    if any(
        word in name
        for word in [
            "network", "bandwidth", "transfer",
            "data transfer", "cdn", "load balancer"
        ]
    ):
        return "Network"

    if any(
        word in name
        for word in [
            "database", "rds", "sql",
            "cosmos", "cloud sql"
        ]
    ):
        return "Database"

    return "Other"


# ============================================================
# 7. GENERATE OPTIMIZATION RECOMMENDATIONS
# ============================================================

def generate_recommendations(
    expensive_services,
    high_cost_resources
):

    recommendations = []

    # Service-level recommendations.
    for _, row in expensive_services.iterrows():

        category = classify_service(row["ServiceName"])

        if category == "Compute":
            suggestion = (
                "Review compute utilization, instance sizing "
                "and scheduling. Check whether workloads "
                "can use smaller or scheduled resources."
            )

        elif category == "Storage":
            suggestion = (
                "Review storage growth, retention policies, "
                "backup duplication and storage tiers."
            )

        elif category == "Network":
            suggestion = (
                "Investigate data transfer charges, "
                "network traffic patterns and possible "
                "data transfer optimization."
            )

        elif category == "Database":
            suggestion = (
                "Review database sizing, workload patterns "
                "and storage configuration."
            )

        else:
            suggestion = (
                "Investigate the service's cost drivers "
                "and compare usage with business demand."
            )

        recommendations.append({
            "ProviderName": row["ProviderName"],
            "ItemType": "Service",
            "ItemName": row["ServiceName"],
            "BillingCurrency": row["BillingCurrency"],
            "CurrentCost": row["TotalCost"],
            "Priority": row["OptimizationPriority"],
            "Recommendation": suggestion,
        })

    # Resource-level recommendations.
    for _, row in high_cost_resources.iterrows():

        recommendations.append({
            "ProviderName": row["ProviderName"],
            "ItemType": "Resource",
            "ItemName": row["ResourceId"],
            "BillingCurrency": row["BillingCurrency"],
            "CurrentCost": row["TotalCost"],
            "Priority": row["OptimizationPriority"],
            "Recommendation": (
                "Investigate this high-cost resource. "
                "Review its usage, configuration, ownership "
                "and business requirement before making changes."
            ),
        })

    result = pd.DataFrame(recommendations)

    if not result.empty:
        result = result.sort_values(
            ["Priority", "CurrentCost"],
            ascending=[True, False]
        )

    return result


# ============================================================
# 8. ESTIMATE POTENTIAL SAVINGS
# ============================================================

def calculate_potential_savings(expensive_services):

    result = expensive_services.copy()

    result["ServiceCategory"] = (
        result["ServiceName"].apply(classify_service)
    )

    result["AssumedSavingsRate"] = (
        result["ServiceCategory"]
        .map(SAVINGS_RATES)
        .fillna(SAVINGS_RATES["Other"])
    )

    result["EstimatedPotentialSavings"] = (
        result["TotalCost"]
        * result["AssumedSavingsRate"]
    ).round(2)

    result["SavingsAssumption"] = (
        result["AssumedSavingsRate"] * 100
    ).round(1).astype(str) + "%"
    
    result["EstimateType"] = (
        "Illustrative scenario - not verified savings"
    )

    return result


# ============================================================
# 9. DEPARTMENT AND PROJECT ANALYSIS
# ============================================================

def create_allocation_reports(allocation):

    if allocation is None:
        return None, None

    department_report = None
    project_report = None

    if "Department" in allocation.columns:

        department_report = (
            allocation.groupby(
                [
                    "ProviderName",
                    "Department",
                ],
                dropna=False
            )["BilledCost"]
            .sum()
            .reset_index(name="TotalCost")
            .sort_values("TotalCost", ascending=False)
        )

    if "ProjectName" in allocation.columns:

        project_report = (
            allocation.groupby(
                [
                    "ProviderName",
                    "ProjectName",
                ],
                dropna=False
            )["BilledCost"]
            .sum()
            .reset_index(name="TotalCost")
            .sort_values("TotalCost", ascending=False)
        )

    return department_report, project_report


# ============================================================
# 10. CREATE BUSINESS INSIGHTS
# ============================================================

def create_business_insights(
    provider_cost,
    expensive_services,
    high_cost_resources,
    savings
):

    lines = []

    lines.append("FINOPSFLOW - CLOUD COST OPTIMIZATION INSIGHTS")
    lines.append("=" * 60)

    total_cost = provider_cost["TotalCost"].sum()

    lines.append(
        f"Total cloud spending: {total_cost:,.2f}"
    )

    lines.append("\nPROVIDER COST INSIGHTS")
    lines.append("-" * 40)

    for _, row in provider_cost.iterrows():

        lines.append(
            f"{row['ProviderName']} "
            f"({row['BillingCurrency']}): "
            f"{row['TotalCost']:,.2f}"
        )

    lines.append("\nTOP EXPENSIVE SERVICES")
    lines.append("-" * 40)

    for _, row in expensive_services.head(5).iterrows():

        lines.append(
            f"{row['ProviderName']} - "
            f"{row['ServiceName']}: "
            f"{row['TotalCost']:,.2f} "
            f"{row['BillingCurrency']}"
        )

    lines.append("\nHIGH-COST RESOURCES")
    lines.append("-" * 40)

    for _, row in high_cost_resources.head(5).iterrows():

        lines.append(
            f"{row['ProviderName']} - "
            f"{row['ResourceId']}: "
            f"{row['TotalCost']:,.2f} "
            f"{row['BillingCurrency']}"
        )

    lines.append("\nILLUSTRATIVE SAVINGS SCENARIO")
    lines.append("-" * 40)

    savings_total = savings[
        "EstimatedPotentialSavings"
    ].sum()

    lines.append(
        f"Estimated potential savings: "
        f"{savings_total:,.2f}"
    )

    lines.append(
        "Note: Savings are based on assumed percentages. "
        "They are not verified or guaranteed."
    )

    lines.append(
        "\nRecommendations require business and technical "
        "validation before implementation."
    )

    output_file = OUTPUT_DIR / "business_insights.txt"

    output_file.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


# ============================================================
# 11. CREATE CHARTS
# ============================================================

def create_charts(provider_cost, expensive_services):

    # Provider comparison: separate currency groups.
    for currency in sorted(
        provider_cost["BillingCurrency"].unique()
    ):

        data = provider_cost[
            provider_cost["BillingCurrency"] == currency
        ].copy()

        plt.figure(figsize=(9, 5))

        plt.bar(
            data["ProviderName"],
            data["TotalCost"]
        )

        plt.title(
            f"Cloud Provider Cost Comparison ({currency})"
        )
        plt.xlabel("Cloud Provider")
        plt.ylabel(f"Total Cost ({currency})")
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()

        safe_currency = "".join(
            c for c in currency
            if c.isalnum() or c in ("-", "_")
        )

        plt.savefig(
            OUTPUT_DIR
            / f"provider_cost_comparison_{safe_currency}.png",
            dpi=150
        )

        plt.close()

    # Top services by provider and currency.
    for (provider, currency), group in expensive_services.groupby(
        ["ProviderName", "BillingCurrency"]
    ):

        data = group.nlargest(10, "TotalCost")

        plt.figure(figsize=(10, 6))

        plt.barh(
            data["ServiceName"].astype(str),
            data["TotalCost"]
        )

        plt.title(
            f"Top Cloud Services - {provider} ({currency})"
        )
        plt.xlabel(f"Total Cost ({currency})")
        plt.ylabel("Service")
        plt.gca().invert_yaxis()
        plt.tight_layout()

        safe_currency = "".join(
            c for c in currency
            if c.isalnum() or c in ("-", "_")
        )

        plt.savefig(
            OUTPUT_DIR
            / f"{provider.lower()}_service_cost_{safe_currency}.png",
            dpi=150
        )

        plt.close()


# ============================================================
# 12. SAVE REPORTS AND RUN PIPELINE
# ============================================================

def save_report(data, filename):

    if data is not None:
        data.to_csv(
            OUTPUT_DIR / filename,
            index=False
        )

        print(f"Saved: {filename}")


def main():

    print("=" * 65)
    print("FINOPSFLOW - CLOUD COST OPTIMIZATION INSIGHTS")
    print("=" * 65)

    try:

        billing = load_billing_data()

        allocation = load_allocation_data()

        provider_cost, service_cost, resource_cost = (
            run_cost_analysis(billing)
        )

        expensive_services = identify_expensive_services(
            service_cost
        )

        high_cost_resources = identify_high_cost_resources(
            resource_cost
        )

        recommendations = generate_recommendations(
            expensive_services,
            high_cost_resources
        )

        savings = calculate_potential_savings(
            expensive_services
        )

        department_report, project_report = (
            create_allocation_reports(allocation)
        )

        # Save CSV reports.
        save_report(
            provider_cost,
            "provider_cost_comparison.csv"
        )

        save_report(
            expensive_services,
            "expensive_services.csv"
        )

        save_report(
            high_cost_resources,
            "high_cost_resources.csv"
        )

        save_report(
            recommendations,
            "optimization_recommendations.csv"
        )

        save_report(
            savings,
            "potential_savings.csv"
        )

        save_report(
            department_report,
            "department_cost_analysis.csv"
        )

        save_report(
            project_report,
            "project_cost_analysis.csv"
        )

        # Save main analysis as Parquet.
        expensive_services.to_parquet(
            OUTPUT_DIR / "optimization_analysis.parquet",
            index=False
        )

        # Save business insights.
        create_business_insights(
            provider_cost,
            expensive_services,
            high_cost_resources,
            savings
        )

        # Create charts.
        create_charts(
            provider_cost,
            expensive_services
        )

        print("\n========== PROVIDER COST COMPARISON ==========")

        print(
            provider_cost.round(2).to_string(index=False)
        )

        print("\n========== TOP EXPENSIVE SERVICES ==========")

        print(
            expensive_services.head(10)
            .round(2)
            .to_string(index=False)
        )

        print("\n========== POTENTIAL SAVINGS ==========")

        print(
            f"{savings['EstimatedPotentialSavings'].sum():,.2f}"
        )

        print(
            "\nNote: Potential savings are illustrative "
            "assumptions, not guaranteed reductions."
        )

        print("\n========== DAY 13 COMPLETED ==========")

        print(f"Output folder: {OUTPUT_DIR}")

    except Exception as error:

        print("\nERROR:", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
