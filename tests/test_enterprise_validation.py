
import pandas as pd

from src.enterprise_validation import validate_enterprise_data


def create_test_data():
    vendors = pd.DataFrame({
        "vendor_id": ["V001", "V002"],
        "vendor_name": ["Vendor A", "Vendor B"],
        "category": ["IT", "Finance"],
        "inherent_risk": ["Low", "Medium"],
        "performance_score": [85, 90],
        "sla_compliance_pct": [95, 92],
        "open_issues": [2, 3]
    })

    contracts = pd.DataFrame({
        "contract_id": ["C001", "C002"],
        "vendor_id": ["V001", "V002"],
        "contract_start": ["2026-01-01", "2026-02-01"],
        "contract_end": ["2027-01-01", "2027-02-01"],
        "annual_value_inr": [100000, 200000],
        "obligations_total": [10, 20],
        "obligations_met": [8, 15],
        "contract_status": ["Active", "Active"]
    })

    actions = pd.DataFrame({
        "action_id": ["RA001", "RA002"],
        "vendor_id": ["V001", "V002"],
        "action_title": ["Review SLA", "Resolve issue"],
        "owner": ["Team A", "Team B"],
        "priority": ["High", "Medium"],
        "status": ["Open", "In Progress"],
        "target_date": ["2026-12-20", "2026-12-25"]
    })

    return vendors, contracts, actions


def test_valid_data_has_no_findings():
    vendors, contracts, actions = create_test_data()

    findings = validate_enterprise_data(
        vendors, contracts, actions
    )

    assert findings.empty


def test_invalid_performance_score_is_detected():
    vendors, contracts, actions = create_test_data()

    vendors.loc[0, "performance_score"] = 150

    findings = validate_enterprise_data(
        vendors, contracts, actions
    )

    assert (
        (findings["field"] == "performance_score")
        & (findings["issue"] == "Value outside 0–100 range")
    ).any()


def test_duplicate_vendor_id_is_detected():
    vendors, contracts, actions = create_test_data()

    vendors.loc[1, "vendor_id"] = "V001"

    findings = validate_enterprise_data(
        vendors, contracts, actions
    )

    assert (
        findings["issue"] == "Duplicate vendor ID"
    ).any()


def test_invalid_contract_obligations_are_detected():
    vendors, contracts, actions = create_test_data()

    contracts.loc[0, "obligations_met"] = 15

    findings = validate_enterprise_data(
        vendors, contracts, actions
    )

    assert (
        findings["issue"] == "Invalid obligation counts"
    ).any()
