
import pandas as pd

REQUIRED_VENDOR_COLUMNS = [
    "vendor_id",
    "vendor_name",
    "category",
    "inherent_risk",
    "relationship_status",
    "performance_score",
    "sla_compliance_pct",
    "open_issues"
]


def validate_vendors(df: pd.DataFrame) -> pd.DataFrame:
    """Return data-quality findings without modifying source data."""

    findings = []

    missing_columns = [
        column for column in REQUIRED_VENDOR_COLUMNS
        if column not in df.columns
    ]

    for column in missing_columns:
        findings.append({
            "record_id": "DATASET",
            "field": column,
            "issue": "Missing required column",
            "severity": "Critical"
        })

    if missing_columns:
        return pd.DataFrame(findings)

    for idx, row in df.iterrows():
        record_id = str(row.get("vendor_id", f"row_{idx}"))

        for field in REQUIRED_VENDOR_COLUMNS:
            if pd.isna(row[field]) or str(row[field]).strip() == "":
                findings.append({
                    "record_id": record_id,
                    "field": field,
                    "issue": "Missing value",
                    "severity": "High"
                })

        for field in ["performance_score", "sla_compliance_pct"]:
            value = row[field]

            if pd.notna(value):
                if not 0 <= float(value) <= 100:
                    findings.append({
                        "record_id": record_id,
                        "field": field,
                        "issue": "Value outside 0–100 range",
                        "severity": "High"
                    })

    duplicates = df[df["vendor_id"].duplicated(keep=False)]

    for _, row in duplicates.iterrows():
        findings.append({
            "record_id": str(row["vendor_id"]),
            "field": "vendor_id",
            "issue": "Duplicate vendor ID",
            "severity": "Critical"
        })

    return pd.DataFrame(
        findings,
        columns=["record_id", "field", "issue", "severity"]
    )
