
import pandas as pd
import numpy as np
import duckdb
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

OUTPUT_DIR = BASE_DIR / "analytics" / "cost_allocation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAPPING_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "combined"
    / "resource_allocation_mapping.csv"
)

print("=" * 65)
print("FINOPSFLOW - CLOUD COST ALLOCATION")
print("=" * 65)

# ============================================================
# 2. LOAD STANDARDIZED BILLING DATA
# ============================================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Standardized billing file not found: {INPUT_FILE}"
    )

df = pd.read_parquet(INPUT_FILE)

required_columns = [
    "ProviderName",
    "BillingAccountId",
    "ServiceName",
    "ResourceId",
    "RegionId",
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

df["BilledCost"] = pd.to_numeric(
    df["BilledCost"],
    errors="coerce"
)

df = df.dropna(
    subset=["ProviderName", "BilledCost"]
).copy()

df["BillingAccountId"] = (
    df["BillingAccountId"].fillna("Unknown Account").astype(str)
)

df["ResourceId"] = (
    df["ResourceId"].fillna("Unknown Resource").astype(str)
)

df["ServiceName"] = (
    df["ServiceName"].fillna("Unknown Service").astype(str)
)

df["RegionId"] = (
    df["RegionId"].fillna("Unknown Region").astype(str)
)

print("\nBilling data loaded successfully.")
print("Total billing records:", len(df))
print("Cloud providers:", df["ProviderName"].nunique())

# ============================================================
# 3. CREATE RESOURCE ALLOCATION MAPPING
# ============================================================
# Department, project and environment are not present in the
# billing data. We create illustrative metadata for practice.
#
# The mapping is saved only once. If it already exists, it is
# reused so that your manual changes are preserved.

if not MAPPING_FILE.exists():

    resources = (
        df[
            [
                "ProviderName",
                "BillingAccountId",
                "ResourceId",
                "ServiceName"
            ]
        ]
        .drop_duplicates(
            subset=[
                "ProviderName",
                "BillingAccountId",
                "ResourceId"
            ]
        )
        .sort_values(
            [
                "ProviderName",
                "BillingAccountId",
                "ResourceId"
            ]
        )
        .reset_index(drop=True)
    )

    departments = [
        "Engineering",
        "Data Analytics",
        "Product",
        "Marketing"
    ]

    projects = [
        "Cloud Platform",
        "Data Warehouse",
        "Customer Analytics",
        "Digital Commerce"
    ]

    environments = [
        "Production",
        "Staging",
        "Development"
    ]

    resources["Department"] = [
        departments[i % len(departments)]
        for i in range(len(resources))
    ]

    resources["ProjectName"] = [
        projects[i % len(projects)]
        for i in range(len(resources))
    ]

    resources["Environment"] = [
        environments[i % len(environments)]
        for i in range(len(resources))
    ]

    resources.to_csv(MAPPING_FILE, index=False)

    print("\nIllustrative allocation mapping created:")
    print(MAPPING_FILE)

else:
    print("\nExisting allocation mapping found.")
    print("Reusing existing mapping; it will not be overwritten.")

# ============================================================
# 4. LOAD AND VALIDATE ALLOCATION MAPPING
# ============================================================

mapping = pd.read_csv(MAPPING_FILE)

mapping_keys = [
    "ProviderName",
    "BillingAccountId",
    "ResourceId"
]

mapping_required = mapping_keys + [
    "Department",
    "ProjectName",
    "Environment"
]

missing_mapping_columns = [
    col for col in mapping_required
    if col not in mapping.columns
]

if missing_mapping_columns:
    raise ValueError(
        "Allocation mapping is missing columns: "
        f"{missing_mapping_columns}"
    )

for col in mapping_keys:
    mapping[col] = mapping[col].astype(str)

if mapping.duplicated(subset=mapping_keys).any():
    raise ValueError(
        "Duplicate resource keys found in allocation mapping."
    )

# ============================================================
# 5. JOIN BILLING DATA WITH ALLOCATION MAPPING
# ============================================================

for col in mapping_keys:
    df[col] = df[col].astype(str)

allocated_df = df.merge(
    mapping[
        mapping_keys
        + ["Department", "ProjectName", "Environment"]
    ],
    on=mapping_keys,
    how="left",
    validate="many_to_one",
    indicator=True
)

unmapped_records = (
    allocated_df["_merge"] == "left_only"
).sum()

print("\n========== MAPPING VALIDATION ==========")
print("Total billing records:", len(allocated_df))
print("Unmapped billing records:", unmapped_records)

allocated_df.drop(columns=["_merge"], inplace=True)

if unmapped_records > 0:
    print(
        "WARNING: Some resources are not mapped. "
        "Review the mapping CSV."
    )

# ============================================================
# 6. DUCKDB CONNECTION
# ============================================================

con = duckdb.connect(database=":memory:")

con.register("allocated_billing", allocated_df)

# ============================================================
# 7. COST ALLOCATION BY PROVIDER
# ============================================================

print("\n========== COST BY PROVIDER ==========")

provider_allocation = con.execute("""
    SELECT
        ProviderName,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost
    FROM allocated_billing
    GROUP BY ProviderName, BillingCurrency
    ORDER BY TotalCost DESC
""").df()

provider_allocation["CostContributionPct"] = (
    provider_allocation.groupby("BillingCurrency")["TotalCost"]
    .transform(lambda x: x / x.sum() * 100)
)

print(provider_allocation.round(2).to_string(index=False))

# ============================================================
# 8. COST ALLOCATION BY BILLING ACCOUNT
# ============================================================

print("\n========== COST BY BILLING ACCOUNT ==========")

account_allocation = con.execute("""
    SELECT
        ProviderName,
        BillingAccountId,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost,
        COUNT(DISTINCT ResourceId) AS TotalResources
    FROM allocated_billing
    GROUP BY
        ProviderName,
        BillingAccountId,
        BillingCurrency
    ORDER BY TotalCost DESC
""").df()

account_allocation["CostContributionPct"] = (
    account_allocation.groupby(
        ["ProviderName", "BillingCurrency"]
    )["TotalCost"]
    .transform(lambda x: x / x.sum() * 100)
)

print(account_allocation.round(2).to_string(index=False))

# ============================================================
# 9. COST ALLOCATION BY SERVICE
# ============================================================

print("\n========== COST BY SERVICE ==========")

service_allocation = con.execute("""
    SELECT
        ProviderName,
        ServiceName,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost,
        COUNT(DISTINCT ResourceId) AS TotalResources
    FROM allocated_billing
    GROUP BY
        ProviderName,
        ServiceName,
        BillingCurrency
    ORDER BY TotalCost DESC
""").df()

service_allocation["CostContributionPct"] = (
    service_allocation.groupby(
        ["ProviderName", "BillingCurrency"]
    )["TotalCost"]
    .transform(lambda x: x / x.sum() * 100)
)

print(service_allocation.round(2).to_string(index=False))

# ============================================================
# 10. COST ALLOCATION BY RESOURCE
# ============================================================

print("\n========== COST BY RESOURCE ==========")

resource_allocation = con.execute("""
    SELECT
        ProviderName,
        BillingAccountId,
        ResourceId,
        ServiceName,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost
    FROM allocated_billing
    GROUP BY
        ProviderName,
        BillingAccountId,
        ResourceId,
        ServiceName,
        BillingCurrency
    ORDER BY TotalCost DESC
""").df()

resource_allocation["CostContributionPct"] = (
    resource_allocation.groupby(
        ["ProviderName", "BillingCurrency"]
    )["TotalCost"]
    .transform(lambda x: x / x.sum() * 100)
)

print(resource_allocation.head(10).round(2).to_string(index=False))

# ============================================================
# 11. COST ALLOCATION BY DEPARTMENT
# ============================================================

print("\n========== COST BY DEPARTMENT ==========")

department_allocation = con.execute("""
    SELECT
        Department,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost,
        COUNT(DISTINCT ResourceId) AS TotalResources
    FROM allocated_billing
    GROUP BY Department, BillingCurrency
    ORDER BY TotalCost DESC
""").df()

department_allocation["CostContributionPct"] = (
    department_allocation.groupby("BillingCurrency")["TotalCost"]
    .transform(lambda x: x / x.sum() * 100)
)

print(department_allocation.round(2).to_string(index=False))

# ============================================================
# 12. COST ALLOCATION BY PROJECT
# ============================================================

print("\n========== COST BY PROJECT ==========")

project_allocation = con.execute("""
    SELECT
        ProjectName,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost,
        COUNT(DISTINCT ResourceId) AS TotalResources
    FROM allocated_billing
    GROUP BY ProjectName, BillingCurrency
    ORDER BY TotalCost DESC
""").df()

project_allocation["CostContributionPct"] = (
    project_allocation.groupby("BillingCurrency")["TotalCost"]
    .transform(lambda x: x / x.sum() * 100)
)

print(project_allocation.round(2).to_string(index=False))

# ============================================================
# 13. COST ALLOCATION BY ENVIRONMENT
# ============================================================

print("\n========== COST BY ENVIRONMENT ==========")

environment_allocation = con.execute("""
    SELECT
        Environment,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost
    FROM allocated_billing
    GROUP BY Environment, BillingCurrency
    ORDER BY TotalCost DESC
""").df()

environment_allocation["CostContributionPct"] = (
    environment_allocation.groupby("BillingCurrency")["TotalCost"]
    .transform(lambda x: x / x.sum() * 100)
)

print(environment_allocation.round(2).to_string(index=False))

# ============================================================
# 14. DEPARTMENT AND PROVIDER COMPARISON
# ============================================================

print("\n========== DEPARTMENT BY PROVIDER ==========")

department_provider = con.execute("""
    SELECT
        Department,
        ProviderName,
        BillingCurrency,
        ROUND(SUM(BilledCost), 2) AS TotalCost
    FROM allocated_billing
    GROUP BY
        Department,
        ProviderName,
        BillingCurrency
    ORDER BY Department, TotalCost DESC
""").df()

print(department_provider.round(2).to_string(index=False))

# ============================================================
# 15. SAVE ALLOCATED DATASET
# ============================================================

allocated_df.to_parquet(
    OUTPUT_DIR / "allocated_cloud_billing.parquet",
    engine="pyarrow",
    compression="snappy",
    index=False
)

# ============================================================
# 16. EXPORT ALL ALLOCATION REPORTS
# ============================================================

reports = {
    "provider_allocation.csv": provider_allocation,
    "account_allocation.csv": account_allocation,
    "service_allocation.csv": service_allocation,
    "resource_allocation.csv": resource_allocation,
    "department_allocation.csv": department_allocation,
    "project_allocation.csv": project_allocation,
    "environment_allocation.csv": environment_allocation,
    "department_provider_allocation.csv": department_provider
}

for filename, report_df in reports.items():

    report_df.to_csv(
        OUTPUT_DIR / filename,
        index=False
    )

    print("Saved:", filename)

# ============================================================
# 17. COST RECONCILIATION
# ============================================================

original_total = df["BilledCost"].sum()

allocated_total = allocated_df["BilledCost"].sum()

difference = original_total - allocated_total

print("\n========== COST RECONCILIATION ==========")

print("Original billing total:", round(original_total, 2))
print("Allocated billing total:", round(allocated_total, 2))
print("Difference:", round(difference, 6))

if not np.isclose(original_total, allocated_total):
    raise ValueError(
        "Cost reconciliation failed! "
        "Check the allocation mapping and joined dataset."
    )

print("Cost reconciliation: PASSED")

# ============================================================
# 18. FINAL SUMMARY
# ============================================================

print("\n========== FINAL SUMMARY ==========")

print("Total Billing Records:", len(allocated_df))

print(
    "Total Cloud Spending:",
    round(allocated_total, 2)
)

print(
    "Total Departments:",
    allocated_df["Department"].nunique()
)

print(
    "Total Projects:",
    allocated_df["ProjectName"].nunique()
)

print(
    "Total Environments:",
    allocated_df["Environment"].nunique()
)

print("\nOutput Folder:")
print(OUTPUT_DIR)

con.close()

print("\n" + "=" * 65)
print("DAY 9 CLOUD COST ALLOCATION COMPLETED!")
print("=" * 65)
