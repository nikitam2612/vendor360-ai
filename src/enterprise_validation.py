
import pandas as pd


def validate_enterprise_data(vendors, contracts, actions):
    """
    Validate vendor, contract and remediation datasets.
    Returns a consolidated data-quality findings report.
    """

    findings = []

    def add_finding(record_id, dataset, field, issue, severity):
        findings.append({
            "dataset": dataset,
            "record_id": str(record_id),
            "field": field,
            "issue": issue,
            "severity": severity
        })

    # 1. VENDOR VALIDATION
    vendor_required = [
        "vendor_id",
        "vendor_name",
        "category",
        "inherent_risk",
        "performance_score",
        "sla_compliance_pct",
        "open_issues"
    ]

    for column in vendor_required:
        if column not in vendors.columns:
            add_finding(
                "DATASET", "Vendors", column,
                "Missing required column", "Critical"
            )

    if all(col in vendors.columns for col in vendor_required):

        for _, row in vendors.iterrows():
            record_id = row["vendor_id"]

            for column in vendor_required:
                if pd.isna(row[column]) or str(row[column]).strip() == "":
                    add_finding(
                        record_id, "Vendors", column,
                        "Missing required value", "High"
                    )

            for column in ["performance_score", "sla_compliance_pct"]:
                value = pd.to_numeric(row[column], errors="coerce")

                if pd.notna(row[column]) and pd.isna(value):
                    add_finding(
                        record_id, "Vendors", column,
                        "Non-numeric value", "High"
                    )
                elif pd.notna(value) and not 0 <= value <= 100:
                    add_finding(
                        record_id, "Vendors", column,
                        "Value outside 0–100 range", "High"
                    )

        duplicates = vendors[
            vendors["vendor_id"].duplicated(keep=False)
        ]

        for _, row in duplicates.iterrows():
            add_finding(
                row["vendor_id"], "Vendors", "vendor_id",
                "Duplicate vendor ID", "Critical"
            )

    # Build vendor reference set safely
    if "vendor_id" in vendors.columns:
        known_vendor_ids = set(vendors["vendor_id"].dropna())
    else:
        known_vendor_ids = set()

    # 2. CONTRACT VALIDATION
    contract_required = [
        "contract_id",
        "vendor_id",
        "contract_start",
        "contract_end",
        "annual_value_inr",
        "obligations_total",
        "obligations_met",
        "contract_status"
    ]

    for column in contract_required:
        if column not in contracts.columns:
            add_finding(
                "DATASET", "Contracts", column,
                "Missing required column", "Critical"
            )

    if all(col in contracts.columns for col in contract_required):

        for _, row in contracts.iterrows():
            record_id = row["contract_id"]

            for column in contract_required:
                if pd.isna(row[column]) or str(row[column]).strip() == "":
                    add_finding(
                        record_id, "Contracts", column,
                        "Missing required value", "High"
                    )

            if (
                pd.notna(row["vendor_id"])
                and row["vendor_id"] not in known_vendor_ids
            ):
                add_finding(
                    record_id, "Contracts", "vendor_id",
                    "Unknown vendor reference", "Critical"
                )

            start = pd.to_datetime(
                row["contract_start"], errors="coerce"
            )
            end = pd.to_datetime(
                row["contract_end"], errors="coerce"
            )

            if pd.isna(start) or pd.isna(end):
                add_finding(
                    record_id, "Contracts", "contract dates",
                    "Invalid contract date", "High"
                )
            elif start > end:
                add_finding(
                    record_id, "Contracts", "contract dates",
                    "Contract start date is after end date", "High"
                )

            total = pd.to_numeric(
                row["obligations_total"], errors="coerce"
            )
            met = pd.to_numeric(
                row["obligations_met"], errors="coerce"
            )

            if pd.isna(total) or pd.isna(met):
                add_finding(
                    record_id, "Contracts", "obligations",
                    "Non-numeric obligation count", "High"
                )
            elif total < 0 or met < 0 or met > total:
                add_finding(
                    record_id, "Contracts", "obligations",
                    "Invalid obligation counts", "High"
                )

        duplicates = contracts[
            contracts["contract_id"].duplicated(keep=False)
        ]

        for _, row in duplicates.iterrows():
            add_finding(
                row["contract_id"], "Contracts", "contract_id",
                "Duplicate contract ID", "Critical"
            )

    # 3. REMEDIATION ACTION VALIDATION
    action_required = [
        "action_id",
        "vendor_id",
        "action_title",
        "owner",
        "priority",
        "status",
        "target_date"
    ]

    for column in action_required:
        if column not in actions.columns:
            add_finding(
                "DATASET", "Remediation Actions", column,
                "Missing required column", "Critical"
            )

    if all(col in actions.columns for col in action_required):

        valid_statuses = [
            "Open", "In Progress", "Blocked", "Completed"
        ]

        valid_priorities = [
            "Critical", "High", "Medium", "Low"
        ]

        for _, row in actions.iterrows():
            record_id = row["action_id"]

            for column in action_required:
                if pd.isna(row[column]) or str(row[column]).strip() == "":
                    add_finding(
                        record_id, "Remediation Actions", column,
                        "Missing required value", "High"
                    )

            if (
                pd.notna(row["vendor_id"])
                and row["vendor_id"] not in known_vendor_ids
            ):
                add_finding(
                    record_id, "Remediation Actions", "vendor_id",
                    "Unknown vendor reference", "Critical"
                )

            if (
                pd.notna(row["status"])
                and row["status"] not in valid_statuses
            ):
                add_finding(
                    record_id, "Remediation Actions", "status",
                    "Invalid action status", "Medium"
                )

            if (
                pd.notna(row["priority"])
                and row["priority"] not in valid_priorities
            ):
                add_finding(
                    record_id, "Remediation Actions", "priority",
                    "Invalid action priority", "Medium"
                )

            if pd.notna(row["target_date"]):
                date_value = pd.to_datetime(
                    row["target_date"], errors="coerce"
                )

                if pd.isna(date_value):
                    add_finding(
                        record_id, "Remediation Actions", "target_date",
                        "Invalid target date", "High"
                    )

        duplicates = actions[
            actions["action_id"].duplicated(keep=False)
        ]

        for _, row in duplicates.iterrows():
            add_finding(
                row["action_id"], "Remediation Actions", "action_id",
                "Duplicate action ID", "Critical"
            )

    return pd.DataFrame(
        findings,
        columns=[
            "dataset",
            "record_id",
            "field",
            "issue",
            "severity"
        ]
    )
