
from src.data_loader import load_all
from src.risk_engine import calculate_vendor_risk
from src.remediation_engine import prioritize_remediation_actions
from src.insights_engine import get_vendor_investigation


def prepare_investigation_data():

    vendors, contracts, actions = load_all()

    risk_results = calculate_vendor_risk(
        vendors,
        actions
    )

    prioritized_actions = prioritize_remediation_actions(
        actions,
        risk_results
    )

    return (
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    )


def test_vendor_investigation_returns_complete_report():

    (
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    ) = prepare_investigation_data()

    vendor_id = vendors.iloc[0]["vendor_id"]

    result = get_vendor_investigation(
        vendor_id,
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    )

    assert result is not None

    assert result["vendor"]["vendor_id"] == vendor_id

    assert result["risk"]["vendor_id"] == vendor_id

    assert not result["contracts"].empty

    assert "risk_score" in result["risk"].index

    assert not result["breakdown"].empty

    assert isinstance(result["reasons"], list)

    assert isinstance(result["recommendations"], list)


def test_investigation_risk_breakdown_matches_total_score():

    (
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    ) = prepare_investigation_data()

    vendor_id = vendors.iloc[0]["vendor_id"]

    result = get_vendor_investigation(
        vendor_id,
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    )

    component_total = result["breakdown"]["Points"].sum()

    expected_score = result["risk"]["risk_score"]

    assert round(component_total, 2) == round(expected_score, 2)


def test_unknown_vendor_returns_none():

    (
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    ) = prepare_investigation_data()

    result = get_vendor_investigation(
        "INVALID_VENDOR",
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    )

    assert result is None


def test_investigation_only_contains_selected_vendor_records():

    (
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    ) = prepare_investigation_data()

    vendor_id = vendors.iloc[0]["vendor_id"]

    result = get_vendor_investigation(
        vendor_id,
        vendors,
        contracts,
        actions,
        risk_results,
        prioritized_actions
    )

    assert (
        result["contracts"]["vendor_id"] == vendor_id
    ).all()

    assert (
        result["actions"]["vendor_id"] == vendor_id
    ).all()
