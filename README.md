
# FinOpsFlow
## Cloud Cost Intelligence & Unit Economics Engine

### Project Overview

FinOpsFlow is a cloud cost analytics project designed to analyze
billing data from AWS, Microsoft Azure and Google Cloud Platform.

The project helps identify cloud spending patterns, compare
cloud providers and understand resource-level costs.

### Week 1 - Data Engineering Foundation

#### Day 1: Project Setup
- Created project structure.
- Configured Python environment.
- Installed required packages.

#### Day 2: Mock Billing Data Generation
- Generated AWS billing data.
- Generated Azure billing data.
- Generated GCP billing data.
- Created 2,160 mock billing records.

#### Day 3: Data Ingestion
- Inspected CSV datasets using Pandas.
- Converted CSV files into Parquet.
- Combined cloud billing datasets.

#### Day 4: Data Cleaning
- Checked missing values.
- Removed duplicate records.
- Validated dates and numeric fields.
- Saved cleaned Parquet data.

#### Day 5: FOCUS-Inspired Standardization
- Standardized AWS billing data.
- Standardized Azure billing data.
- Standardized GCP billing data.
- Created a common 12-column structure.

#### Day 6: Cloud Cost Analytics
- Provider-wise cost analysis.
- Service-wise cost analysis.
- Region-wise cost analysis.
- Daily and monthly cost analysis.
- Top 10 expensive resources.

#### Day 7: Pipeline Validation
- Validated generated datasets.
- Checked record counts.
- Reconciled cloud costs.
- Verified analysis reports.
- Generated pipeline validation report.

### Technologies Used

- Python
- Pandas
- DuckDB
- PyArrow
- Parquet
- SQL
- Git and GitHub

### Project Data

Cloud providers:
- AWS
- Microsoft Azure
- Google Cloud Platform

Expected mock records: 2,160

### Main Output Files

- cleaned_cloud_billing.parquet
- focus_standardized.parquet
- pipeline_validation_report.csv

### How to Run

From the project root:

```bash
python backend/scripts/generate_mock_data.py
python backend/scripts/inspect_billing_data.py
python backend/scripts/convert_to_parquet.py
python backend/scripts/clean_billing_data.py
python backend/scripts/standardize_focus.py
python backend/scripts/cloud_cost_analysis.py
python backend/scripts/validate_pipeline.py
```

### Current Project Status

Week 1: Data Engineering Foundation


# FinOpsFlow

## Cloud Cost Intelligence & Unit Economics Engine

### Week 2 – Advanced Cloud Cost Analytics

### Project Overview

During Week 2, the focus is on developing advanced cloud cost analytics features to understand spending patterns, allocate cloud expenses, measure unit economics, detect unusual costs, forecast future spending and identify cost optimization opportunities.

The analytics modules use standardized billing data from AWS, Microsoft Azure and Google Cloud Platform.

### Day 8: Daily Cloud Cost Trends

- Calculated daily cloud spending.
- Compared AWS, Azure and GCP spending trends.
- Calculated day-over-day cost changes.
- Calculated daily cost percentage changes.
- Implemented 7-day moving averages.
- Identified highest and lowest spending days.
- Generated daily cost trend reports and visualizations.

**Main File:**
- `daily_cost_trends.py`

**Output Folder:**
- `backend/analytics/daily_trends/`

### Day 9: Cloud Cost Allocation

- Implemented provider-wise cost allocation.
- Implemented account-wise cost allocation.
- Implemented service-wise cost allocation.
- Implemented resource-wise cost allocation.
- Allocated cloud costs across departments.
- Allocated costs across projects and environments.
- Calculated cost contribution percentages.
- Created resource allocation mapping data.

**Main File:**
- `cost_allocation.py`

**Additional Dataset:**
- `resource_allocation_mapping.csv`

**Output Folder:**
- `backend/analytics/cost_allocation/`

### Day 10: Unit Economics

- Generated synthetic business activity data.
- Calculated cost per active customer-day.
- Calculated cost per transaction.
- Calculated cost per 1,000 API requests.
- Generated daily unit economics reports.
- Created provider-wise unit economics summaries.
- Generated monthly unit economics reports.
- Visualized unit economics metrics.

**Main Files:**
- `generate_business_activity.py`
- `unit_economics.py`

**Additional Dataset:**
- `business_activity.csv`

**Output Folder:**
- `backend/analytics/unit_economics/`

### Day 11: Cloud Cost Anomaly Detection

- Analysed daily cloud spending.
- Calculated average and standard deviation.
- Implemented Z-Score statistical analysis.
- Implemented rolling 7-day baseline analysis.
- Identified unusual cloud spending patterns.
- Classified anomalies by severity.
- Generated provider-wise anomaly reports.
- Created anomaly detection visualizations.

**Main File:**
- `anomaly_detection.py`

**Techniques Used:**
- Statistical Analysis
- Standard Deviation
- Z-Score
- Rolling Average

**Output Folder:**
- `backend/analytics/anomaly_detection/`

### Day 12: Cloud Cost Forecasting

- Analysed historical cloud spending.
- Implemented 7-day moving averages.
- Applied Linear Regression for cost forecasting.
- Generated historical predicted costs.
- Forecasted cloud spending for the next 30 days.
- Compared actual and predicted spending.
- Generated provider-wise forecast summaries.
- Created forecasting visualizations.

**Main File:**
- `cloud_cost_forecasting.py`

**Algorithms Used:**
- Moving Average
- Linear Regression

**Output Folder:**
- `backend/analytics/forecasting/`

### Day 13: Cloud Cost Optimization Insights

- Identified expensive cloud services.
- Detected high-cost cloud resources.
- Compared AWS, Azure and GCP spending.
- Analysed department-wise and project-wise costs.
- Generated rule-based optimization recommendations.
- Estimated potential cloud cost savings.
- Generated business insights.
- Created cost optimization visualizations.

**Main File:**
- `cloud_cost_optimization.py`

**Output Folder:**
- `backend/analytics/optimization/`

**Note:** Potential savings are illustrative estimates based on assumed savings percentages, not verified or guaranteed cost reductions.

### Day 14: Week 2 Review and Integration

- Review all Week 2 analytics modules.
- Validate generated reports and datasets.
- Check cost calculations and data consistency.
- Verify provider-wise analytics.
- Integrate analytical outputs.
- Prepare datasets for future dashboard development.
- Update project documentation.

### Technologies Used

- Python
- Pandas
- NumPy
- DuckDB
- Matplotlib
- Scikit-learn
- PyArrow
- Parquet
- SQL
- Git and GitHub

### Main Analytics Features

1. Daily Cloud Cost Trends
2. Cloud Cost Allocation
3. Unit Economics
4. Cloud Cost Anomaly Detection
5. Cloud Cost Forecasting
6. Cloud Cost Optimization Insights

### Main Output Reports

- `daily_cost_trends.csv`
- `provider_allocation.csv`
- `department_allocation.csv`
- `daily_unit_economics.csv`
- `provider_unit_economics_summary.csv`
- `detected_anomalies.csv`
- `provider_anomaly_summary.csv`
- `30_day_cost_forecast.csv`
- `forecast_summary.csv`
- `expensive_services.csv`
- `high_cost_resources.csv`
- `optimization_recommendations.csv`
- `potential_savings.csv`
- `business_insights.txt`

### How to Run

Run individual analytics modules from the project root:

```bash
python backend/scripts/daily_cost_trends.py

python backend/scripts/cost_allocation.py

python backend/scripts/generate_business_activity.py

python backend/scripts/unit_economics.py

python backend/scripts/anomaly_detection.py

python backend/scripts/cloud_cost_forecasting.py

python backend/scripts/cloud_cost_optimization.py
```

### Current Project Status

**Week 2:** Advanced Cloud Cost Analytics

**Note:** Week 2 implementation scripts and analytics workflows have been developed. Successful execution and validation of each module should be confirmed before marking all features as completed.
