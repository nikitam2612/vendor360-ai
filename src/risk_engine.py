
import pandas as pd


def calculate_vendor_risk(vendors, actions):
    """
    Calculate vendor risk scores using inherent risk,
    performance, SLA compliance and open remediation issues.
    """

    results = vendors.copy()

    # Convert numeric fields safely
    results["performance_score"] = pd.to_numeric(
        results["performance_score"], errors="coerce"
    )

    results["sla_compliance_pct"] = pd.to_numeric(
        results["sla_compliance_pct"], errors="coerce"
    )

    results["open_issues"] = pd.to_numeric(
        results["open_issues"], errors="coerce"
    )

    # Inherent risk contribution
    risk_map = {
        "Low": 10,
        "Medium": 20,
        "High": 30
    }

    results["inherent_risk_points"] = (
        results["inherent_risk"].map(risk_map).fillna(20)
    )

    # Performance risk: lower performance means higher risk
    results["performance_risk_points"] = (
        100 - results["performance_score"]
    ).clip(0, 100) * 0.30

    # SLA risk: lower compliance means higher risk
    results["sla_risk_points"] = (
        100 - results["sla_compliance_pct"]
    ).clip(0, 100) * 0.30

    # Open issues contribution, capped at 20 points
    results["issue_risk_points"] = (
        results["open_issues"].clip(lower=0, upper=20)
    )

    # Total risk score
    results["risk_score"] = (
        results["inherent_risk_points"]
        + results["performance_risk_points"]
        + results["sla_risk_points"]
        + results["issue_risk_points"]
    ).round(2)

    # Risk classification
    def classify_risk(score):
        if score >= 70:
            return "Critical"
        elif score >= 50:
            return "High"
        elif score >= 30:
            return "Medium"
        return "Low"

    results["risk_level"] = results["risk_score"].apply(
        classify_risk
    )

    return results.sort_values(
        "risk_score", ascending=False
    )
