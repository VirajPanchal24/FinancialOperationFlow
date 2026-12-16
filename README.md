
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
