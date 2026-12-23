
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression


# ============================================================
# FINOPSFLOW - CLOUD COST FORECASTING
# Moving Average + Linear Regression
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR
    / "backend"
    / "data"
    / "processed"
    / "combined"
    / "focus_standardized.parquet"
)

OUTPUT_DIR = (
    BASE_DIR
    / "backend"
    / "analytics"
    / "forecasting"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FORECAST_DAYS = 30
MOVING_AVERAGE_DAYS = 7


def load_billing_data():
    """Load and validate standardized billing data."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    df = pd.read_parquet(INPUT_FILE)

    required_columns = [
        "ProviderName",
        "ChargePeriodStart",
        "BilledCost",
        "BillingCurrency",
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    df["ChargePeriodStart"] = pd.to_datetime(
        df["ChargePeriodStart"],
        errors="coerce"
    ).dt.normalize()

    df["BilledCost"] = pd.to_numeric(
        df["BilledCost"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "ProviderName",
            "ChargePeriodStart",
            "BilledCost",
            "BillingCurrency",
        ]
    )

    if df.empty:
        raise ValueError("No valid billing records found.")

    if (df["BilledCost"] < 0).any():
        raise ValueError(
            "Negative billed costs found. Review billing data first."
        )

    print("\nBilling data loaded successfully.")
    print(f"Total billing records: {len(df)}")
    print(
        "Providers:",
        ", ".join(sorted(df["ProviderName"].unique()))
    )

    return df


def prepare_daily_cost(df):
    """Aggregate billing records into daily provider costs."""

    daily = (
        df.groupby(
            [
                "ChargePeriodStart",
                "ProviderName",
                "BillingCurrency",
            ],
            as_index=False
        )["BilledCost"]
        .sum()
        .rename(
            columns={
                "ChargePeriodStart": "UsageDate",
                "BilledCost": "DailyCost",
            }
        )
    )

    daily = daily.sort_values(
        ["ProviderName", "BillingCurrency", "UsageDate"]
    ).reset_index(drop=True)

    # Add missing calendar days as zero-cost days.
    # This assumes a missing provider/date means no recorded spend.
    completed_groups = []

    for (provider, currency), group in daily.groupby(
        ["ProviderName", "BillingCurrency"]
    ):
        date_range = pd.date_range(
            group["UsageDate"].min(),
            group["UsageDate"].max(),
            freq="D"
        )

        completed = (
            group.set_index("UsageDate")
            .reindex(date_range)
        )

        completed.index.name = "UsageDate"
        completed["DailyCost"] = (
            completed["DailyCost"].fillna(0)
        )
        completed["ProviderName"] = provider
        completed["BillingCurrency"] = currency

        completed_groups.append(
            completed.reset_index()
        )

    daily = pd.concat(
        completed_groups,
        ignore_index=True
    )

    daily = daily.sort_values(
        ["ProviderName", "BillingCurrency", "UsageDate"]
    ).reset_index(drop=True)

    print("\nDaily cost data prepared.")
    print(f"Daily provider records: {len(daily)}")

    return daily


def calculate_moving_average(daily):
    """Calculate trailing 7-day moving average."""

    daily = daily.sort_values(
        ["ProviderName", "BillingCurrency", "UsageDate"]
    ).copy()

    daily["MovingAverage7Day"] = (
        daily.groupby(
            ["ProviderName", "BillingCurrency"]
        )["DailyCost"]
        .transform(
            lambda values: values.rolling(
                window=MOVING_AVERAGE_DAYS,
                min_periods=1
            ).mean()
        )
    )

    return daily


def forecast_provider(group):
    """Fit linear regression and forecast future daily costs."""

    group = group.sort_values("UsageDate").copy()
    group = group.reset_index(drop=True)

    if len(group) < 2:
        raise ValueError(
            "At least two daily observations are required "
            "for linear regression."
        )

    # Convert dates into sequential day numbers.
    group["DayNumber"] = np.arange(len(group))

    X = group[["DayNumber"]]
    y = group["DailyCost"]

    model = LinearRegression()
    model.fit(X, y)

    # Historical fitted predictions.
    group["LinearRegressionPredictedCost"] = (
        model.predict(X)
    )

    # Do not allow negative forecast costs.
    group["LinearRegressionPredictedCost"] = (
        group["LinearRegressionPredictedCost"].clip(lower=0)
    )

    # Forecast the next 30 days.
    future_day_numbers = np.arange(
        len(group),
        len(group) + FORECAST_DAYS
    )

    future_dates = pd.date_range(
        start=group["UsageDate"].max()
        + pd.Timedelta(days=1),
        periods=FORECAST_DAYS,
        freq="D"
    )

    future_predictions = model.predict(
        future_day_numbers.reshape(-1, 1)
    )

    future_predictions = np.clip(
        future_predictions,
        0,
        None
    )

    future = pd.DataFrame(
        {
            "UsageDate": future_dates,
            "ProviderName": group["ProviderName"].iloc[0],
            "BillingCurrency": group[
                "BillingCurrency"
            ].iloc[0],
            "ForecastDay": future_day_numbers,
            "ForecastCost": future_predictions,
        }
    )

    # A constant baseline using the latest 7-day average.
    last_7_day_average = (
        group["DailyCost"]
        .tail(MOVING_AVERAGE_DAYS)
        .mean()
    )

    future["MovingAverageForecast"] = (
        last_7_day_average
    )

    # Forecast summary.
    summary = {
        "ProviderName": group["ProviderName"].iloc[0],
        "BillingCurrency": group[
            "BillingCurrency"
        ].iloc[0],
        "HistoricalDays": len(group),
        "HistoricalTotalCost": group["DailyCost"].sum(),
        "Latest7DayAverage": last_7_day_average,
        "RegressionDailyTrend": model.coef_[0],
        "Forecast30DayTotal": future["ForecastCost"].sum(),
        "MovingAverage30DayTotal": (
            future["MovingAverageForecast"].sum()
        ),
        "ForecastMethod": "Linear Regression",
    }

    return group, future, summary


def create_forecasts(daily):
    """Forecast costs separately for each provider and currency."""

    historical_results = []
    forecast_results = []
    summaries = []

    for _, group in daily.groupby(
        ["ProviderName", "BillingCurrency"]
    ):
        historical, future, summary = forecast_provider(
            group
        )

        historical_results.append(historical)
        forecast_results.append(future)
        summaries.append(summary)

    historical_df = pd.concat(
        historical_results,
        ignore_index=True
    )

    forecast_df = pd.concat(
        forecast_results,
        ignore_index=True
    )

    summary_df = pd.DataFrame(summaries)

    return historical_df, forecast_df, summary_df


def create_charts(historical, forecast):
    """Create one historical and forecast chart per provider."""

    providers = sorted(
        historical["ProviderName"].unique()
    )

    for provider in providers:
        history = historical[
            historical["ProviderName"] == provider
        ].copy()

        future = forecast[
            forecast["ProviderName"] == provider
        ].copy()

        for currency in sorted(
            history["BillingCurrency"].unique()
        ):
            h = history[
                history["BillingCurrency"] == currency
            ]

            f = future[
                future["BillingCurrency"] == currency
            ]

            plt.figure(figsize=(12, 6))

            plt.plot(
                h["UsageDate"],
                h["DailyCost"],
                label="Actual Daily Cost"
            )

            plt.plot(
                h["UsageDate"],
                h["MovingAverage7Day"],
                label="7-Day Moving Average"
            )

            plt.plot(
                h["UsageDate"],
                h["LinearRegressionPredictedCost"],
                label="Historical Regression Fit"
            )

            plt.plot(
                f["UsageDate"],
                f["ForecastCost"],
                label="30-Day Linear Regression Forecast",
                linestyle="--"
            )

            plt.title(
                f"{provider} Cloud Cost Forecast ({currency})"
            )
            plt.xlabel("Date")
            plt.ylabel(f"Cloud Cost ({currency})")
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            plt.tight_layout()

            safe_currency = "".join(
                c for c in currency
                if c.isalnum() or c in ("-", "_")
            )

            chart_path = (
                OUTPUT_DIR
                / f"{provider.lower()}_{safe_currency}_forecast.png"
            )

            plt.savefig(
                chart_path,
                dpi=150,
                bbox_inches="tight"
            )
            plt.close()

            print(f"Chart saved: {chart_path.name}")


def main():
    print("=" * 65)
    print("FINOPSFLOW - CLOUD COST FORECASTING")
    print("Moving Average + Linear Regression")
    print("=" * 65)

    try:
        billing = load_billing_data()

        daily = prepare_daily_cost(billing)

        daily = calculate_moving_average(daily)

        historical, forecast, summary = create_forecasts(
            daily
        )

        # Save daily historical analysis.
        historical.to_csv(
            OUTPUT_DIR / "historical_cost_analysis.csv",
            index=False
        )

        # Save future forecast.
        forecast.to_csv(
            OUTPUT_DIR / "30_day_cost_forecast.csv",
            index=False
        )

        # Save provider forecast summary.
        summary.to_csv(
            OUTPUT_DIR / "forecast_summary.csv",
            index=False
        )

        # Save Parquet datasets.
        historical.to_parquet(
            OUTPUT_DIR / "historical_cost_analysis.parquet",
            index=False
        )

        forecast.to_parquet(
            OUTPUT_DIR / "30_day_cost_forecast.parquet",
            index=False
        )

        # Create forecast charts.
        create_charts(historical, forecast)

        print("\n========== FORECAST SUMMARY ==========")

        print(
            summary.round(2).to_string(index=False)
        )

        print("\n========== OUTPUT FILES ==========")

        for file in sorted(OUTPUT_DIR.iterdir()):
            if file.is_file():
                print(file.name)

        print("\nForecasting completed successfully.")

    except Exception as error:
        print("\nERROR:", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
