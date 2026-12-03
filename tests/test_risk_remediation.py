
import pandas as pd

from src.risk_engine import calculate_vendor_risk
from src.remediation_engine import prioritize_remediation_actions


def test_vendor_risk_score_is_calculated_correctly():

    vendors = pd.DataFrame({
        "vendor_id": ["V001"],
        "performance_score": [80],
        "sla_compliance_pct": [90],
        "open_issues": [2],
        "inherent_risk": ["High"]
    })

    actions = pd.DataFrame()

    result = calculate_vendor_risk(vendors, actions)

    assert result.iloc[0]["risk_score"] == 41.0
    assert result.iloc[0]["risk_level"] == "Medium"


def test_low_risk_vendor_is_classified_correctly():

    vendors = pd.DataFrame({
        "vendor_id": ["V002"],
        "performance_score": [100],
        "sla_compliance_pct": [100],
        "open_issues": [0],
        "inherent_risk": ["Low"]
    })

    result = calculate_vendor_risk(
        vendors,
        pd.DataFrame()
    )

    assert result.iloc[0]["risk_score"] == 10.0
    assert result.iloc[0]["risk_level"] == "Low"


def test_overdue_remediation_action_is_prioritized():

    today = pd.Timestamp.today().normalize()

    actions = pd.DataFrame({
        "action_id": ["A001"],
        "vendor_id": ["V001"],
        "priority": ["High"],
        "status": ["Blocked"],
        "target_date": [
            (today - pd.Timedelta(days=5)).strftime("%Y-%m-%d")
        ]
    })

    risk_results = pd.DataFrame({
        "vendor_id": ["V001"],
        "risk_score": [40.0],
        "risk_level": ["Medium"]
    })

    result = prioritize_remediation_actions(
        actions,
        risk_results
    )

    assert bool(result.iloc[0]["is_overdue"]) is True
    assert result.iloc[0]["remediation_score"] == 85.0
    assert result.iloc[0]["remediation_priority"] == "Urgent"


def test_completed_action_is_not_overdue():

    today = pd.Timestamp.today().normalize()

    actions = pd.DataFrame({
        "action_id": ["A002"],
        "vendor_id": ["V001"],
        "priority": ["High"],
        "status": ["Completed"],
        "target_date": [
            (today - pd.Timedelta(days=5)).strftime("%Y-%m-%d")
        ]
    })

    risk_results = pd.DataFrame({
        "vendor_id": ["V001"],
        "risk_score": [40.0],
        "risk_level": ["Medium"]
    })

    result = prioritize_remediation_actions(
        actions,
        risk_results
    )

    assert bool(result.iloc[0]["is_overdue"]) is False
    assert result.iloc[0]["remediation_priority"] == "Completed"
