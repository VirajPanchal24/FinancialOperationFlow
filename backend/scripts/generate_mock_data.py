
import csv
import random
from datetime import date, timedelta, datetime
from pathlib import Path


# -------------------------------------------------
# 1. PROJECT PATH
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"

random.seed(42)

TOTAL_DAYS = 90


# -------------------------------------------------
# 2. AWS RESOURCE INFORMATION
# -------------------------------------------------

AWS_RESOURCES = [
    {
        "service": "Amazon EC2",
        "resource": "i-aws-ec2-001",
        "account": "AWS-ACC-001",
        "region": "ap-south-1",
        "base_cost": 1800,
        "base_usage": 24
    },
    {
        "service": "Amazon EC2",
        "resource": "i-aws-ec2-002",
        "account": "AWS-ACC-001",
        "region": "ap-south-1",
        "base_cost": 1500,
        "base_usage": 20
    },
    {
        "service": "Amazon S3",
        "resource": "s3-aws-001",
        "account": "AWS-ACC-002",
        "region": "ap-south-1",
        "base_cost": 450,
        "base_usage": 100
    },
    {
        "service": "Amazon S3",
        "resource": "s3-aws-002",
        "account": "AWS-ACC-002",
        "region": "ap-south-1",
        "base_cost": 350,
        "base_usage": 80
    },
    {
        "service": "Amazon RDS",
        "resource": "rds-aws-001",
        "account": "AWS-ACC-001",
        "region": "ap-south-1",
        "base_cost": 1200,
        "base_usage": 24
    },
    {
        "service": "AWS Lambda",
        "resource": "lambda-aws-001",
        "account": "AWS-ACC-003",
        "region": "ap-south-1",
        "base_cost": 300,
        "base_usage": 50000
    },
    {
        "service": "Amazon CloudWatch",
        "resource": "cw-aws-001",
        "account": "AWS-ACC-003",
        "region": "ap-south-1",
        "base_cost": 250,
        "base_usage": 100
    },
    {
        "service": "Amazon EBS",
        "resource": "ebs-aws-001",
        "account": "AWS-ACC-001",
        "region": "ap-south-1",
        "base_cost": 400,
        "base_usage": 200
    }
]


# -------------------------------------------------
# 3. AZURE RESOURCE INFORMATION
# -------------------------------------------------

AZURE_RESOURCES = [
    {
        "service": "Virtual Machines",
        "resource": "vm-azure-001",
        "account": "AZ-SUB-001",
        "region": "centralindia",
        "base_cost": 1700,
        "base_usage": 24
    },
    {
        "service": "Virtual Machines",
        "resource": "vm-azure-002",
        "account": "AZ-SUB-001",
        "region": "centralindia",
        "base_cost": 1400,
        "base_usage": 20
    },
    {
        "service": "Blob Storage",
        "resource": "blob-azure-001",
        "account": "AZ-SUB-002",
        "region": "centralindia",
        "base_cost": 420,
        "base_usage": 100
    },
    {
        "service": "Blob Storage",
        "resource": "blob-azure-002",
        "account": "AZ-SUB-002",
        "region": "centralindia",
        "base_cost": 320,
        "base_usage": 80
    },
    {
        "service": "Azure SQL Database",
        "resource": "sql-azure-001",
        "account": "AZ-SUB-001",
        "region": "centralindia",
        "base_cost": 1150,
        "base_usage": 24
    },
    {
        "service": "Azure Functions",
        "resource": "func-azure-001",
        "account": "AZ-SUB-003",
        "region": "centralindia",
        "base_cost": 280,
        "base_usage": 50000
    },
    {
        "service": "Azure Monitor",
        "resource": "monitor-azure-001",
        "account": "AZ-SUB-003",
        "region": "centralindia",
        "base_cost": 240,
        "base_usage": 100
    },
    {
        "service": "Managed Disks",
        "resource": "disk-azure-001",
        "account": "AZ-SUB-001",
        "region": "centralindia",
        "base_cost": 380,
        "base_usage": 200
    }
]


# -------------------------------------------------
# 4. GCP RESOURCE INFORMATION
# -------------------------------------------------

GCP_RESOURCES = [
    {
        "service": "Compute Engine",
        "resource": "compute-gcp-001",
        "account": "GCP-PROJ-001",
        "region": "asia-south1",
        "base_cost": 1650,
        "base_usage": 24
    },
    {
        "service": "Compute Engine",
        "resource": "compute-gcp-002",
        "account": "GCP-PROJ-001",
        "region": "asia-south1",
        "base_cost": 1350,
        "base_usage": 20
    },
    {
        "service": "Cloud Storage",
        "resource": "storage-gcp-001",
        "account": "GCP-PROJ-002",
        "region": "asia-south1",
        "base_cost": 400,
        "base_usage": 100
    },
    {
        "service": "Cloud Storage",
        "resource": "storage-gcp-002",
        "account": "GCP-PROJ-002",
        "region": "asia-south1",
        "base_cost": 300,
        "base_usage": 80
    },
    {
        "service": "Cloud SQL",
        "resource": "sql-gcp-001",
        "account": "GCP-PROJ-001",
        "region": "asia-south1",
        "base_cost": 1100,
        "base_usage": 24
    },
    {
        "service": "Cloud Functions",
        "resource": "functions-gcp-001",
        "account": "GCP-PROJ-003",
        "region": "asia-south1",
        "base_cost": 260,
        "base_usage": 50000
    },
    {
        "service": "Cloud Monitoring",
        "resource": "monitor-gcp-001",
        "account": "GCP-PROJ-003",
        "region": "asia-south1",
        "base_cost": 220,
        "base_usage": 100
    },
    {
        "service": "Persistent Disk",
        "resource": "disk-gcp-001",
        "account": "GCP-PROJ-001",
        "region": "asia-south1",
        "base_cost": 360,
        "base_usage": 200
    }
]


# -------------------------------------------------
# 5. GENERATE DATE RANGE
# -------------------------------------------------

end_date = date.today()

dates = [
    end_date - timedelta(days=i)
    for i in range(TOTAL_DAYS - 1, -1, -1)
]


# -------------------------------------------------
# 6. GENERATE REALISTIC BILLING VALUES
# -------------------------------------------------

def generate_cost(resource, current_date, provider):

    variation = random.uniform(0.85, 1.15)

    cost = resource["base_cost"] * variation

    usage = resource["base_usage"] * random.uniform(0.85, 1.15)

    # Add one deliberate spending spike for future
    # anomaly detection practice.

    spike_date = end_date - timedelta(days=7)

    if (
        provider == "AWS"
        and resource["resource"] == "i-aws-ec2-001"
        and current_date == spike_date
    ):
        cost *= 2.5
        usage *= 2.5

    return round(cost, 2), round(usage, 2)


# -------------------------------------------------
# 7. AWS BILLING CSV GENERATOR
# -------------------------------------------------

def generate_aws():

    folder = RAW_DIR / "aws"
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / "aws_billing.csv"

    columns = [
        "UsageStartDate",
        "LinkedAccountId",
        "ProductName",
        "ResourceId",
        "Region",
        "UsageAmount",
        "UnblendedCost",
        "Currency"
    ]

    rows = []

    for current_date in dates:

        for resource in AWS_RESOURCES:

            cost, usage = generate_cost(
                resource, current_date, "AWS"
            )

            rows.append({
                "UsageStartDate": current_date.isoformat(),
                "LinkedAccountId": resource["account"],
                "ProductName": resource["service"],
                "ResourceId": resource["resource"],
                "Region": resource["region"],
                "UsageAmount": usage,
                "UnblendedCost": cost,
                "Currency": "INR"
            })

    write_csv(file_path, columns, rows)

    print(f"AWS dataset created: {len(rows)} records")


# -------------------------------------------------
# 8. AZURE BILLING CSV GENERATOR
# -------------------------------------------------

def generate_azure():

    folder = RAW_DIR / "azure"
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / "azure_billing.csv"

    columns = [
        "UsageDate",
        "SubscriptionId",
        "ServiceName",
        "ResourceId",
        "Region",
        "Quantity",
        "Cost",
        "Currency"
    ]

    rows = []

    for current_date in dates:

        for resource in AZURE_RESOURCES:

            cost, usage = generate_cost(
                resource, current_date, "AZURE"
            )

            rows.append({
                "UsageDate": current_date.isoformat(),
                "SubscriptionId": resource["account"],
                "ServiceName": resource["service"],
                "ResourceId": resource["resource"],
                "Region": resource["region"],
                "Quantity": usage,
                "Cost": cost,
                "Currency": "INR"
            })

    write_csv(file_path, columns, rows)

    print(f"Azure dataset created: {len(rows)} records")


# -------------------------------------------------
# 9. GCP BILLING CSV GENERATOR
# -------------------------------------------------

def generate_gcp():

    folder = RAW_DIR / "gcp"
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / "gcp_billing.csv"

    columns = [
        "UsageStartTime",
        "ProjectId",
        "ServiceDescription",
        "ResourceName",
        "Region",
        "UsageAmount",
        "Cost",
        "Currency"
    ]

    rows = []

    for current_date in dates:

        for resource in GCP_RESOURCES:

            cost, usage = generate_cost(
                resource, current_date, "GCP"
            )

            rows.append({
                "UsageStartTime": datetime.combine(
                    current_date,
                    datetime.min.time()
                ).isoformat(),
                "ProjectId": resource["account"],
                "ServiceDescription": resource["service"],
                "ResourceName": resource["resource"],
                "Region": resource["region"],
                "UsageAmount": usage,
                "Cost": cost,
                "Currency": "INR"
            })

    write_csv(file_path, columns, rows)

    print(f"GCP dataset created: {len(rows)} records")


# -------------------------------------------------
# 10. COMMON CSV WRITER
# -------------------------------------------------

def write_csv(file_path, columns, rows):

    with open(
        file_path,
        mode="w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(rows)


# -------------------------------------------------
# 11. MAIN EXECUTION
# -------------------------------------------------

if __name__ == "__main__":

    print("=" * 50)
    print("FINOPSFLOW BILLING DATA GENERATOR")
    print("=" * 50)

    generate_aws()
    generate_azure()
    generate_gcp()

    print("=" * 50)
    print("ALL BILLING DATASETS GENERATED SUCCESSFULLY!")
    print(f"Billing period: {dates[0]} to {dates[-1]}")
    print(f"Total records: {TOTAL_DAYS * 24}")
    print(f"Output folder: {RAW_DIR}")
    print("=" * 50)
