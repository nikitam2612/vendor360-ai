
import pandas as pd


# --------------------------------------------------
# 1. VENDOR MANAGEMENT INSIGHTS ENGINE
# --------------------------------------------------

def generate_vendor_insights(vendor_risk, prioritized_actions):
    """
    Generate transparent, rule-based vendor management insights.
    Uses synthetic demonstration data and prototype risk rules.
    """

    insights = []

    # Identify critical-risk vendors
    critical_vendors = vendor_risk[
        vendor_risk["risk_level"] == "Critical"
    ]

    high_risk_vendors = vendor_risk[
        vendor_risk["risk_level"] == "High"
    ]

    if not critical_vendors.empty:
        insights.append({
            "category": "Critical Vendor Risk",
            "severity": "Critical",
            "finding": (
                f"{len(critical_vendors)} vendor(s) have a critical "
                "risk score and require immediate review."
            ),
            "recommendation": (
                "Escalate these vendors for management review and "
                "agree on a documented risk mitigation plan."
            )
        })

    if not high_risk_vendors.empty:
        insights.append({
            "category": "High Vendor Risk",
            "severity": "High",
            "finding": (
                f"{len(high_risk_vendors)} vendor(s) are classified "
                "as high risk."
            ),
            "recommendation": (
                "Review their performance, SLA compliance and "
                "outstanding issues. Assign clear monitoring owners."
            )
        })

    # Identify poor-performing vendors
    poor_performance = vendor_risk[
        pd.to_numeric(
            vendor_risk["performance_score"],
            errors="coerce"
        ) < 70
    ]

    if not poor_performance.empty:
        insights.append({
            "category": "Vendor Performance",
            "severity": "High",
            "finding": (
                f"{len(poor_performance)} vendor(s) have a "
                "performance score below 70."
            ),
            "recommendation": (
                "Conduct performance reviews and request corrective "
                "action plans with measurable targets."
            )
        })

    # Identify SLA concerns
    poor_sla = vendor_risk[
        pd.to_numeric(
            vendor_risk["sla_compliance_pct"],
            errors="coerce"
        ) < 80
    ]

    if not poor_sla.empty:
        insights.append({
            "category": "SLA Compliance",
            "severity": "High",
            "finding": (
                f"{len(poor_sla)} vendor(s) have SLA compliance "
                "below 80%."
            ),
            "recommendation": (
                "Review SLA breaches, document root causes and "
                "track corrective actions."
            )
        })

    # Identify overdue remediation actions
    overdue_actions = prioritized_actions[
        prioritized_actions["is_overdue"] == True
    ]

    if not overdue_actions.empty:
        insights.append({
            "category": "Overdue Remediation",
            "severity": "High",
            "finding": (
                f"{len(overdue_actions)} remediation action(s) "
                "are overdue."
            ),
            "recommendation": (
                "Contact action owners, review blockers and establish "
                "revised completion dates."
            )
        })

    # Identify urgent remediation actions
    urgent_actions = prioritized_actions[
        prioritized_actions["remediation_priority"] == "Urgent"
    ]

    if not urgent_actions.empty:
        insights.append({
            "category": "Remediation Priority",
            "severity": "Critical",
            "finding": (
                f"{len(urgent_actions)} remediation action(s) "
                "are classified as urgent."
            ),
            "recommendation": (
                "Prioritize urgent actions, confirm accountable owners "
                "and monitor progress until closure."
            )
        })

    columns = [
        "category",
        "severity",
        "finding",
        "recommendation"
    ]

    return pd.DataFrame(insights, columns=columns)


# --------------------------------------------------
# 2. VENDOR RISK INVESTIGATION ENGINE
# --------------------------------------------------

def get_vendor_investigation(
    vendor_id,
    vendors,
    contracts,
    actions,
    risk_results,
    prioritized_actions
):
    """
    Generate a detailed investigation for one selected vendor.

    Includes:
    - Vendor profile
    - Risk score and component breakdown
    - Associated contracts
    - Remediation activities
    - Overdue actions
    - Risk explanations
    - Recommended follow-up actions
    """

    # Find selected vendor
    vendor_data = vendors[
        vendors["vendor_id"] == vendor_id
    ]

    risk_data = risk_results[
        risk_results["vendor_id"] == vendor_id
    ]

    vendor_contracts = contracts[
        contracts["vendor_id"] == vendor_id
    ].copy()

    vendor_actions = prioritized_actions[
        prioritized_actions["vendor_id"] == vendor_id
    ].copy()

    # Handle missing vendor
    if vendor_data.empty or risk_data.empty:
        return None

    vendor = vendor_data.iloc[0]
    risk = risk_data.iloc[0]

    # --------------------------------------------------
    # RISK EXPLANATIONS
    # --------------------------------------------------

    reasons = []

    if risk["inherent_risk"] == "High":
        reasons.append(
            "High inherent vendor risk."
        )

    if risk["performance_score"] < 70:
        reasons.append(
            "Vendor performance score is below 70."
        )

    if risk["sla_compliance_pct"] < 80:
        reasons.append(
            "SLA compliance is below 80%."
        )

    if risk["open_issues"] >= 5:
        reasons.append(
            "Vendor has 5 or more open issues."
        )

    if not reasons:
        reasons.append(
            "No individual risk trigger identified "
            "by the current investigation rules."
        )

    # --------------------------------------------------
    # MANAGEMENT RECOMMENDATIONS
    # --------------------------------------------------

    recommendations = []

    if risk["inherent_risk"] == "High":
        recommendations.append(
            "Schedule enhanced vendor risk monitoring."
        )

    if risk["performance_score"] < 70:
        recommendations.append(
            "Request a vendor performance improvement plan."
        )

    if risk["sla_compliance_pct"] < 80:
        recommendations.append(
            "Review SLA breaches and agree on corrective measures."
        )

    if risk["open_issues"] >= 5:
        recommendations.append(
            "Review outstanding vendor issues and assign resolution owners."
        )

    # Identify overdue actions for this vendor
    overdue_actions = vendor_actions[
        vendor_actions["is_overdue"] == True
    ].copy()

    if not overdue_actions.empty:
        recommendations.append(
            f"Follow up on {len(overdue_actions)} overdue "
            "remediation action(s)."
        )

    if not recommendations:
        recommendations.append(
            "Continue routine monitoring and periodic vendor reviews."
        )

    # --------------------------------------------------
    # RISK SCORE BREAKDOWN
    # --------------------------------------------------

    component_columns = {
        "Inherent Risk": "inherent_risk_points",
        "Performance Risk": "performance_risk_points",
        "SLA Risk": "sla_risk_points",
        "Open Issues Risk": "issue_risk_points"
    }

    breakdown_data = []

    for label, column in component_columns.items():

        breakdown_data.append({
            "Risk Component": label,
            "Points": float(risk[column])
        })

    breakdown = pd.DataFrame(breakdown_data)

    # --------------------------------------------------
    # RETURN INVESTIGATION RESULTS
    # --------------------------------------------------

    return {
        "vendor": vendor,
        "risk": risk,
        "contracts": vendor_contracts,
        "actions": vendor_actions,
        "overdue_actions": overdue_actions,
        "reasons": reasons,
        "recommendations": recommendations,
        "breakdown": breakdown
    }
