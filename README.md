# FinOpsFlow
## Cloud Cost Intelligence & Unit Economics Engine

## Project Overview

FinOpsFlow is a cloud cost analytics project designed to analyze billing data from AWS, Microsoft Azure and Google Cloud Platform (GCP).

The project helps identify cloud spending patterns, compare cloud providers, understand resource-level costs, measure unit economics, detect unusual spending, forecast future cloud costs and identify cost optimization opportunities.

The project uses Python, SQL, Pandas, DuckDB, statistical analysis and Microsoft Power BI to transform raw cloud billing data into meaningful business insights.

---

# Week 1 – Data Engineering Foundation

## Day 1: Project Setup
- Created project structure.
- Configured Python environment.
- Installed required packages.

## Day 2: Mock Billing Data Generation
- Generated AWS billing data.
- Generated Azure billing data.
- Generated GCP billing data.
- Created 2,160 mock billing records.

## Day 3: Data Ingestion
- Inspected CSV datasets using Pandas.
- Converted CSV files into Parquet.
- Combined cloud billing datasets.

## Day 4: Data Cleaning
- Checked missing values.
- Removed duplicate records.
- Validated dates and numeric fields.
- Saved cleaned Parquet data.

## Day 5: FOCUS-Inspired Standardization
- Standardized AWS billing data.
- Standardized Azure billing data.
- Standardized GCP billing data.
- Created a common 12-column structure.

## Day 6: Cloud Cost Analytics
- Provider-wise cost analysis.
- Service-wise cost analysis.
- Region-wise cost analysis.
- Daily and monthly cost analysis.
- Top 10 expensive resources.
- Provider usage analysis.
- Cost contribution analysis.

## Day 7: Pipeline Validation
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

Cloud Providers:
- AWS
- Microsoft Azure
- Google Cloud Platform

Expected Mock Records: 2,160

### Main Output Files
- cleaned_cloud_billing.parquet
- focus_standardized.parquet
- focus_standardized.csv
- pipeline_validation_report.csv

### How to Run

Run the following commands from the project root:

```bash
python backend/scripts/generate_mock_data.py
python backend/scripts/inspect_billing_data.py
python backend/scripts/convert_to_parquet.py
python backend/scripts/clean_billing_data.py
python backend/scripts/standardize_focus.py
python backend/scripts/cloud_cost_analysis.py
python backend/scripts/validate_pipeline.py
```

---

# Week 2 – Advanced Cloud Cost Analytics

## Project Overview

During Week 2, the focus was on developing advanced cloud cost analytics features to understand spending patterns, allocate cloud expenses, measure unit economics, detect unusual costs, forecast future spending and identify cost optimization opportunities.

The analytics modules use standardized billing data from AWS, Microsoft Azure and Google Cloud Platform.

## Day 8: Daily Cloud Cost Trends
- Calculated daily cloud spending.
- Compared AWS, Azure and GCP spending trends.
- Calculated day-over-day cost changes.
- Calculated daily cost percentage changes.
- Implemented 7-day moving averages.
- Identified highest and lowest spending days.
- Generated daily cost trend reports and visualizations.

**Main File:** `daily_cost_trends.py`

**Output Folder:** `backend/analytics/daily_trends/`

## Day 9: Cloud Cost Allocation
- Implemented provider-wise cost allocation.
- Implemented account-wise cost allocation.
- Implemented service-wise cost allocation.
- Implemented resource-wise cost allocation.
- Allocated cloud costs across departments.
- Allocated costs across projects and environments.
- Calculated cost contribution percentages.
- Created resource allocation mapping data.

**Main File:** `cost_allocation.py`

**Additional Dataset:** `resource_allocation_mapping.csv`

**Output Folder:** `backend/analytics/cost_allocation/`

## Day 10: Unit Economics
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

**Additional Dataset:** `business_activity.csv`

**Output Folder:** `backend/analytics/unit_economics/`

## Day 11: Cloud Cost Anomaly Detection
- Analysed daily cloud spending.
- Calculated average and standard deviation.
- Implemented Z-Score statistical analysis.
- Implemented rolling 7-day baseline analysis.
- Identified unusual cloud spending patterns.
- Classified anomalies by severity.
- Generated provider-wise anomaly reports.
- Created anomaly detection visualizations.

**Main File:** `anomaly_detection.py`

**Techniques Used:**
- Statistical Analysis
- Standard Deviation
- Z-Score
- Rolling Average

**Output Folder:** `backend/analytics/anomaly_detection/`

## Day 12: Cloud Cost Forecasting
- Analysed historical cloud spending.
- Implemented 7-day moving averages.
- Applied Linear Regression for cost forecasting.
- Generated historical predicted costs.
- Forecasted cloud spending for the next 30 days.
- Compared actual and predicted spending.
- Generated provider-wise forecast summaries.
- Created forecasting visualizations.

**Main File:** `cloud_cost_forecasting.py`

**Algorithms Used:**
- Moving Average
- Linear Regression

**Output Folder:** `backend/analytics/forecasting/`

## Day 13: Cloud Cost Optimization Insights
- Identified expensive cloud services.
- Detected high-cost cloud resources.
- Compared AWS, Azure and GCP spending.
- Analysed department-wise and project-wise costs.
- Generated rule-based optimization recommendations.
- Estimated potential cloud cost savings.
- Generated business insights.
- Created cost optimization visualizations.

**Main File:** `cloud_cost_optimization.py`

**Output Folder:** `backend/analytics/optimization/`

**Note:** Potential savings are illustrative estimates based on assumed savings percentages, not verified or guaranteed cost reductions.

## Day 14: Week 2 Review and Integration
- Reviewed Week 2 analytics modules.
- Validated generated reports and datasets.
- Checked cost calculations and data consistency.
- Verified provider-wise analytics.
- Integrated analytical outputs.
- Prepared datasets for dashboard development.
- Updated project documentation.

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
- daily_cost_trends.csv
- provider_allocation.csv
- account_allocation.csv
- department_allocation.csv
- service_allocation.csv
- resource_allocation.csv
- project_allocation.csv
- environment_allocation.csv
- daily_unit_economics.csv
- provider_unit_economics_summary.csv
- detected_anomalies.csv
- provider_anomaly_summary.csv
- 30_day_cost_forecast.csv
- forecast_summary.csv
- expensive_services.csv
- high_cost_resources.csv
- optimization_recommendations.csv
- potential_savings.csv
- business_insights.txt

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

---

# Week 3 – Power BI Dashboard Development

## Day 15: Power BI Dashboard Integration

### Project Overview

During Day 15, Microsoft Power BI Desktop was used to connect and visualize FinOpsFlow analytical datasets.

The dashboard provides interactive visual insights into cloud spending, provider comparisons, cost allocation, resource usage and unit economics.

### Power BI Dashboard Development
- Imported cloud cost analytical datasets.
- Connected daily cloud cost trend datasets.
- Configured data types using Power Query.
- Created relationships between daily cost tables.
- Built KPI cards and analytical charts.
- Visualized cloud cost allocation.
- Created provider-wise cost comparisons.
- Visualized unit economics metrics.
- Created resource and project cost analysis charts.

### KPI Cards
1. Total Cloud Cost

### Power BI Graphs Created

#### A. Cloud Cost Trends and Provider Analysis
1. Daily Cloud Cost Trend
2. Provider Cost Comparison
3. Moving Average Analysis
4. Cost Growth Analysis
5. Anomaly Detection Trend (Rolling Z-Score)
6. Cloud Cost Distribution

#### B. Cloud Cost Allocation Analysis
7. Department-wise Cost Analysis
8. Department Cost Contribution
9. Top 10 Expensive Resources
10. Service-wise Cloud Cost Analysis
11. Environment-wise Cloud Cost Analysis
12. Environment Cost Contribution
13. Cloud Account Cost Analysis

#### C. Resource and Project Analysis
14. Provider-wise Resource Count
15. Provider-wise Resource Cost Analysis
16. Project-wise Cloud Cost Analysis
17. Project Cost Contribution
18. Cloud Cost by Billing Currency
19. Total Cloud Resources by Department

#### D. Unit Economics Analysis
20. Provider-wise Cloud Cost Contribution
21. Average Cost per Customer by Provider
22. Average Cost per Transaction by Provider
23. Average Cost per 1,000 API Requests by Provider

#### E. Billing Analysis
24. Total Billing Records by Cloud Provider

### Dashboard Summary
- Total KPI Cards: 1
- Total Completed Graphs: 24
- Total Completed Visuals: 25

### Main Power BI Datasets
- dashboard_ready_daily_summary.csv
- daily_cost_trends.csv
- department_allocation.csv
- resource_allocation.csv
- service_allocation.csv
- environment_allocation.csv
- account_allocation.csv
- project_allocation.csv

### Power BI Project Folder

`dashboard/power_bi/`

Contains the Power BI dashboard project file (.pbix).

### Technology Used
- Microsoft Power BI Desktop
- Power Query
- Data Modeling
- Data Visualization
- DAX / Power BI Aggregations
- CSV Datasets

---

# Project Technologies

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Database & SQL | DuckDB, SQL |
| Data Storage | CSV, Parquet |
| Statistics | Z-Score, Standard Deviation |
| Forecasting | Moving Average, Linear Regression |
| Visualization | Matplotlib, Power BI |
| Data Transformation | Power Query |
| Version Control | Git, GitHub |

---

# Project Structure

```text
FinOpsFlow/
│
├── backend/
│   ├── data/
│   │   ├── raw/
│   │   └── processed/
│   │
│   ├── scripts/
│   │
│   └── analytics/
│       ├── daily_trends/
│       ├── cost_allocation/
│       ├── unit_economics/
│       ├── anomaly_detection/
│       ├── forecasting/
│       ├── optimization/
│       └── integration/
│
├── dashboard/
│   └── power_bi/
│
├── README.md
└── requirements.txt
```

---

# Current Project Status

| Week | Project Phase | Status |
|---|---|---|
| Week 1 | Data Engineering Foundation | Developed |
| Week 2 | Advanced Cloud Cost Analytics | Developed |
| Week 3 – Day 15 | Power BI Dashboard Development | 24 Graphs + 1 KPI Card completed |
| Week 3 – Day 16 | Dashboard Formatting & Professional Design | In Progress |

---

# Future Development Plans

- Professional Power BI dashboard formatting.
- Interactive provider and date slicers.
- Advanced dashboard navigation and drill-through.
- FastAPI backend development.
- React frontend development.
- Backend and frontend integration.
- Testing and final project documentation.

---

# Important Notes

- FinOpsFlow uses synthetic cloud billing and business activity datasets.
- The common billing schema is FOCUS-inspired and is not claimed to be fully FOCUS-compliant.
- Resource allocation mappings are illustrative.
- Forecasting outputs are model-based estimates.
- Optimization savings are illustrative and require real-world validation.
- Successful execution and validation of each module should be confirmed before treating all outputs as production-ready.

---

# Author

FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine

**Project Domain:** Data Analytics | Cloud FinOps | Business Intelligence | Cloud Cost Optimization

**Built Using:** Python | SQL | DuckDB | Pandas | Power BI | GitHub


# Day 16 – Power BI Dashboard Formatting & Professional Design

## Project: FinOpsFlow
**Cloud Cost Intelligence & Unit Economics Engine**

## Day 16 Overview

Day 16 focused on designing, formatting, and organizing the FinOpsFlow Power BI dashboard into three professional dashboard pages.

The objective was to create a clean, interactive, and easy-to-understand dashboard to analyze cloud spending, cost allocation, unit economics, and cloud cost anomalies across AWS, Microsoft Azure, and Google Cloud Platform (GCP).

---

## Page 1 – Cloud Cost Overview

Created and formatted the main cloud cost overview dashboard.

### KPI Card
- Total Cloud Cost

### Charts Created
1. Daily Cloud Cost Trend
2. Cloud Cost Comparison by Provider
3. 7-Day Moving Average Cloud Cost
4. Average Daily Cloud Cost Growth (%)
5. Cloud Cost Anomaly Detection (Rolling Z-Score)
6. Cloud Cost Distribution by Provider

### Formatting and Design
- Dashboard title and KPI card formatting.
- Six main charts arranged in two columns and three rows.
- White chart backgrounds.
- Subtle light-grey chart borders.
- Consistent chart titles and tooltips.
- Provider-specific colours:
  - AWS – Orange
  - Azure – Blue
  - GCP – Green
- Consistent spacing and alignment.

---

## Page 2 – Cost Allocation Analysis

Created a dedicated dashboard to analyze cloud spending across different business dimensions.

### Charts Created
1. Department-wise Cloud Cost Analysis
2. Department-wise Cost Contribution (%)
3. Top 10 Most Expensive Cloud Resources
4. Service-wise Cloud Cost Analysis
5. Environment-wise Cloud Cost Analysis
6. Environment-wise Cost Contribution (%)
7. Cloud Account Cost Analysis by Provider
8. Total Unique Cloud Resources by Provider
9. Provider-wise Resource Cost Analysis
10. Project-wise Cloud Cost Analysis
11. Project-wise Cost Contribution (%)

### Formatting and Design
- Dashboard title formatting.
- Charts arranged in two columns.
- Consistent chart dimensions and spacing.
- White chart backgrounds.
- Subtle light-grey borders.
- Consistent title font, colour, and alignment.
- Readable data labels and percentage labels.

---

## Page 3 – Unit Economics & Anomaly Analysis

Created a dedicated dashboard to understand cloud spending in relation to business activities and identify unusual cost patterns.

### KPI Cards Created
1. Average Cost per Customer
2. Average Cost per Transaction
3. Average Cost per 1,000 API Requests
4. Total Cloud Billing Records

### Charts Created
1. Average Cost per Customer by Provider
2. Average Cost per Transaction by Provider
3. Average Cost per 1,000 API Requests by Provider
4. Daily Cost per Customer Trend
5. Cloud Cost Anomaly Detection by Provider
6. Average Anomaly Z-Score by Provider
7. Daily Cost per Transaction Trend
8. Daily Cost per 1,000 API Requests Trend

### Formatting and Design
- Four KPI cards arranged in one horizontal row.
- Eight charts arranged in two columns and four rows.
- White chart backgrounds.
- Subtle light-grey borders.
- Consistent chart title formatting.
- Provider-specific colours.
- Readable data labels and axes.

---

## Dashboard Design Standards

Applied consistent formatting across all three dashboard pages.

| Design Element | Formatting |
|---|---|
| Page Size | 16:9 Widescreen |
| Page Background | Light Grey (#F3F6FA) |
| Chart Background | White (#FFFFFF) |
| Chart Border | Light Grey (#D9E1EA) |
| Title Colour | Dark Navy (#183B66) |
| Title Font | Segoe UI |
| Title Alignment | Center |
| Title Weight | Bold |
| AWS | Orange (#FF9900) |
| Azure | Blue (#0078D4) |
| GCP | Green (#34A853) |

## Dashboard Navigation

Created a page navigator to move between:
- Cloud Cost Overview
- Cost Allocation Analysis
- Unit Economics & Anomaly Analysis

Verified navigation between the dashboard pages.

## Day 16 – Final Project Statistics

| Component | Completed |
|---|---:|
| Dashboard Pages | 3 |
| KPI Cards | 5 |
| Charts | 25 |
| Total Visuals | 30 |

## Technologies Used

- Microsoft Power BI Desktop
- Power Query
- CSV datasets
- Power BI Visualizations
- Data Modeling
- Data Aggregation

## Key Outcomes

- Designed a three-page Power BI cloud cost analytics dashboard.
- Presented cloud spending across AWS, Azure, and GCP.
- Visualized department-wise, project-wise, service-wise, and resource-wise costs.
- Analyzed customer, transaction, and API request unit economics.
- Visualized rolling Z-scores for cloud cost anomaly analysis.
- Applied consistent professional formatting across all dashboard pages.
- Organized dashboard navigation for easier report usage.

## Project Status

| Week / Day | Status |
|---|---|
| Week 1 – Data Engineering Foundation | Completed |
| Week 2 – Advanced Cloud Cost Analytics | Developed |
| Day 15 – Power BI Dashboard Integration | Completed |
| Day 16 – Dashboard Formatting & Professional Design | Completed |

## Important Notes

- The project uses synthetic AWS, Azure, and GCP billing datasets.
- Cost allocation mappings are illustrative.
- The standardized billing structure is FOCUS-inspired and is not full official FOCUS compliance.
- Cost per customer represents cost per active customer-day based on the daily activity dataset.
- Rolling Z-Score is an anomaly indicator and does not independently confirm an anomaly.

---

**Project Name:** FinOpsFlow  
**Project Domain:** FinOps / Cloud Cost Analytics / Data Analytics  
**Dashboard Tool:** Microsoft Power BI Desktop


# FinOpsFlow
## Cloud Cost Intelligence & Unit Economics Engine

# Day 17 – Power BI Dashboard Validation & Review

## Overview
Day 17 focused on validating and reviewing the FinOpsFlow Power BI Dashboard developed during Day 15 and Day 16.

The objective was to verify dashboard visuals, KPI cards, chart tooltips, page navigation, chart interactions, and report saving.

## 1. Dashboard Pages Validated

### Page 1 – Cloud Cost Overview
Validated the main cloud cost dashboard.

**KPI Card:**
- Total Cloud Cost

**Charts Validated:**
1. Daily Cloud Cost Trend
2. Cloud Cost Comparison by Provider
3. 7-Day Moving Average Cloud Cost
4. Average Daily Cloud Cost Growth (%)
5. Cloud Cost Anomaly Detection (Rolling Z-Score)
6. Cloud Cost Distribution by Provider

**Validation:**
- All six main charts visible.
- Chart tooltips checked.
- AWS, Azure and GCP provider values checked.
- Total Cloud Cost KPI checked.
- No blank charts or visible errors reported.

### Page 2 – Cost Allocation Analysis

Validated all 11 charts.

**Charts Validated:**
1. Department-wise Cloud Cost Analysis
2. Department Cost Contribution
3. Top 10 Expensive Resources
4. Service-wise Cloud Cost Analysis
5. Environment-wise Cloud Cost Analysis
6. Environment Cost Contribution
7. Cloud Account Cost Analysis
8. Provider-wise Resource Count
9. Provider-wise Resource Cost Analysis
10. Project-wise Cloud Cost Analysis
11. Project Cost Contribution

**Validation:**
- All 11 charts visible.
- Department-wise costs checked.
- Resource costs and Top 10 resources checked.
- Service-wise provider costs checked.
- Environment and project contributions checked.
- Account-wise cost information checked.
- Chart tooltips validated.

### Page 3 – Unit Economics & Anomaly Analysis

Validated all four KPI cards and eight charts.

**KPI Cards:**
1. Average Cost per Customer
2. Average Cost per Transaction
3. Average Cost per 1,000 API Requests
4. Total Cloud Billing Records

**Charts Validated:**
1. Average Cost per Customer by Provider
2. Average Cost per Transaction by Provider
3. Average Cost per 1,000 API Requests by Provider
4. Daily Cost per Customer Trend
5. Cloud Cost Anomaly Detection by Provider
6. Average Anomaly Z-Score by Provider
7. Daily Cost per Transaction Trend
8. Daily Cost per 1,000 API Requests Trend

**Validation:**
- All four KPI cards visible.
- All eight charts visible.
- AWS, Azure and GCP values checked.
- Daily trend chart tooltips checked.
- Anomaly Z-Score values checked.

**Metric Note:** Cost per Customer represents cost per active customer-day, not cost per unique monthly customer.

## 2. Dashboard Navigation Testing

Tested navigation between:
- Cloud Cost Overview
- Cost Allocation Analysis
- Unit Economics & Anomaly Analysis

All three pages opened successfully.

## 3. Chart Interaction Testing

Tested provider selection using the AWS column in the Cloud Cost Comparison chart.

- AWS selection tested.
- Other chart interactions checked.
- Selection clearing tested.

## 4. Final Report Saving

- Power BI report saved successfully.
- No save error reported.

## 5. Dashboard Validation Summary

| Component | Validated |
|---|---:|
| Dashboard Pages | 3 |
| KPI Cards | 5 |
| Main Dashboard Charts | 25 |
| Total Visuals | 30 |
| Page Navigation | Tested |
| Chart Interactions | Tested |
| Report Saving | Completed |

## 6. Technologies Used

- Microsoft Power BI Desktop
- Power Query
- CSV Datasets
- Data Visualization
- Data Modeling
- KPI Analysis
- Cloud Cost Analytics

## 7. Key Learning Outcomes

- Learned how to validate Power BI dashboard visuals.
- Checked chart tooltips and KPI cards.
- Validated cloud provider comparisons.
- Reviewed department, project and resource cost analysis.
- Tested dashboard page navigation.
- Tested chart interactions and cross-filtering.
- Performed final dashboard review and saved the report.

## Project Progress

- Week 1 – Data Engineering Foundation
- Week 2 – Advanced Cloud Cost Analytics
- Day 15 – Power BI Dashboard Development
- Day 16 – Dashboard Formatting & Professional Design
- Day 17 – Dashboard Validation & Review

**Status: Day 17 Completed**

---

*Note: This project uses synthetic cloud billing and business activity datasets. Dashboard validation confirms the tested visuals and interactions, not independent reconciliation of every financial calculation against real cloud-provider invoices.*