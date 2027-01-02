
from fastapi import APIRouter, HTTPException

from backend.api.services.analytics_service import (
    load_dashboard_data
)

router = APIRouter()


@router.get("/total-cost")
def get_total_cloud_cost():

    try:
        df = load_dashboard_data()

        total_cost = df["DailyCost"].sum()

        currencies = df["BillingCurrency"].dropna().unique().tolist()

        if len(currencies) != 1:
            raise HTTPException(
                status_code=409,
                detail="Multiple currencies found. Total cost cannot be combined into one currency."
            )

        return {
            "metric": "Total Cloud Cost",
            "total_cost": round(float(total_cost), 2),
            "currency": currencies[0],
            "total_records": int(len(df)),
            "status": "success"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )



@router.get("/provider-cost")
def get_provider_cost_comparison():

    try:
        df = load_dashboard_data()

        provider_summary = (
            df.groupby(
                ["ProviderName", "BillingCurrency"]
            )
            .agg(
                TotalCost=("DailyCost", "sum"),
                TotalRecords=("DailyCost", "size")
            )
            .reset_index()
        )

        providers = []

        for _, row in provider_summary.iterrows():
            providers.append({
                "provider": row["ProviderName"],
                "currency": row["BillingCurrency"],
                "total_cost": round(float(row["TotalCost"]), 2),
                "total_records": int(row["TotalRecords"])
            })

        return {
            "metric": "Cloud Cost Comparison by Provider",
            "providers": providers,
            "total_providers": len(providers),
            "status": "success"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )



@router.get("/daily-trends")
def get_daily_cost_trends():

    try:
        df = load_dashboard_data()

        daily_summary = (
            df.groupby(
                ["UsageDate", "BillingCurrency"]
            )
            .agg(
                DailyCost=("DailyCost", "sum"),
                TotalRecords=("DailyCost", "size")
            )
            .reset_index()
            .sort_values("UsageDate")
        )

        trends = []

        for _, row in daily_summary.iterrows():
            trends.append({
                "date": row["UsageDate"].strftime("%Y-%m-%d"),
                "currency": row["BillingCurrency"],
                "daily_cost": round(float(row["DailyCost"]), 2),
                "total_records": int(row["TotalRecords"])
            })

        return {
            "metric": "Daily Cloud Cost Trends",
            "total_days": len(trends),
            "daily_trends": trends,
            "status": "success"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )



@router.get("/unit-economics")
def get_unit_economics():

    try:
        df = load_dashboard_data()

        required_columns = [
            "CostPerCustomer",
            "CostPerTransaction",
            "CostPer1000Requests"
        ]

        for column in required_columns:
            if column not in df.columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing column: {column}"
                )

        provider_summary = (
            df.groupby(
                ["ProviderName", "BillingCurrency"]
            )
            .agg(
                CostPerCustomer=("CostPerCustomer", "mean"),
                CostPerTransaction=("CostPerTransaction", "mean"),
                CostPer1000Requests=("CostPer1000Requests", "mean")
            )
            .reset_index()
        )

        results = []

        for _, row in provider_summary.iterrows():
            results.append({
                "provider": row["ProviderName"],
                "currency": row["BillingCurrency"],
                "average_cost_per_customer": round(
                    float(row["CostPerCustomer"]), 2
                ),
                "average_cost_per_transaction": round(
                    float(row["CostPerTransaction"]), 2
                ),
                "average_cost_per_1000_requests": round(
                    float(row["CostPer1000Requests"]), 2
                )
            })

        return {
            "metric": "Cloud Unit Economics",
            "provider_summary": results,
            "total_providers": len(results),
            "status": "success"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
