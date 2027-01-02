
from pathlib import Path
import pandas as pd


# Find the FinOpsFlow project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Dashboard dataset path
DATASET_PATH = (
    PROJECT_ROOT
    / "backend"
    / "analytics"
    / "integration"
    / "dashboard_ready_daily_summary.csv"
)


def load_dashboard_data():
    """
    Load and validate the dashboard-ready cloud cost dataset.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dashboard dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH)

    required_columns = [
        "UsageDate",
        "ProviderName",
        "DailyCost",
        "BillingCurrency"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Convert date column
    df["UsageDate"] = pd.to_datetime(
        df["UsageDate"],
        errors="coerce"
    )

    # Convert cost column to numeric
    df["DailyCost"] = pd.to_numeric(
        df["DailyCost"],
        errors="coerce"
    )

    # Remove rows with invalid required values
    df = df.dropna(
        subset=[
            "UsageDate",
            "ProviderName",
            "DailyCost",
            "BillingCurrency"
        ]
    )

    return df
