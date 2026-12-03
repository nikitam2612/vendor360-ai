
import pandas as pd


def prioritize_remediation_actions(actions, risk_results):
    """
    Prioritize remediation actions using action priority,
    vendor risk, overdue status and current action status.
    """

    results = actions.copy()

    # Attach vendor risk information
    vendor_risk = risk_results[
        ["vendor_id", "risk_score", "risk_level"]
    ].drop_duplicates(subset=["vendor_id"])

    results = results.merge(
        vendor_risk,
        on="vendor_id",
        how="left"
    )

    results["risk_score"] = (
        results["risk_score"].fillna(20)
    )

    results["risk_level"] = (
        results["risk_level"].fillna("Unknown")
    )

    # Convert target dates
    results["target_date"] = pd.to_datetime(
        results["target_date"],
        errors="coerce"
    )

    today = pd.Timestamp.today().normalize()

    # Identify overdue actions
    results["is_overdue"] = (
        (results["target_date"] < today)
        & (results["status"] != "Completed")
    )

    # Action priority points
    priority_map = {
        "Critical": 40,
        "High": 30,
        "Medium": 20,
        "Low": 10
    }

    results["action_priority_points"] = (
        results["priority"]
        .str.title()
        .map(priority_map)
        .fillna(10)
    )

    # Vendor risk contribution
    results["vendor_risk_points"] = (
        results["risk_score"] * 0.5
    )

    # Overdue contribution
    results["overdue_points"] = (
        results["is_overdue"].astype(int) * 25
    )

    # Status contribution
    status_map = {
        "Open": 0,
        "In Progress": 5,
        "Blocked": 10,
        "Completed": -100
    }

    results["status_points"] = (
        results["status"]
        .map(status_map)
        .fillna(0)
    )

    # Calculate final remediation score
    results["remediation_score"] = (
        results["action_priority_points"]
        + results["vendor_risk_points"]
        + results["overdue_points"]
        + results["status_points"]
    ).round(2)

    # Assign remediation priority
    def classify_priority(row):
        if row["status"] == "Completed":
            return "Completed"
        elif row["remediation_score"] >= 70:
            return "Urgent"
        elif row["remediation_score"] >= 50:
            return "High"
        elif row["remediation_score"] >= 30:
            return "Medium"
        return "Low"

    results["remediation_priority"] = results.apply(
        classify_priority,
        axis=1
    )

    # Sort unfinished actions first, highest score first
    results["completed_sort"] = (
        results["status"] == "Completed"
    )

    results = results.sort_values(
        ["completed_sort", "remediation_score"],
        ascending=[True, False]
    )

    return results.drop(columns=["completed_sort"])
