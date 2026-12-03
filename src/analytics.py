
import pandas as pd


def calculate_vendor_kpis(vendors, contracts, actions):
    average_performance = round(
        pd.to_numeric(vendors["performance_score"], errors="coerce").mean(), 2
    )

    average_sla = round(
        pd.to_numeric(vendors["sla_compliance_pct"], errors="coerce").mean(), 2
    )

    high_risk_vendors = int(
        (vendors["inherent_risk"] == "High").sum()
    )

    total_obligations = pd.to_numeric(
        contracts["obligations_total"], errors="coerce"
    ).sum()

    completed_obligations = pd.to_numeric(
        contracts["obligations_met"], errors="coerce"
    ).sum()

    obligation_rate = (
        round(completed_obligations / total_obligations * 100, 2)
        if total_obligations > 0 else 0
    )

    target_dates = pd.to_datetime(
        actions["target_date"], errors="coerce"
    )
    today = pd.Timestamp.today().normalize()

    incomplete = actions["status"] != "Completed"
    overdue_actions = (target_dates < today) & incomplete

    open_statuses = ["Open", "In Progress", "Blocked"]
    open_actions = actions["status"].isin(open_statuses)

    return {
        "average_performance": average_performance,
        "average_sla": average_sla,
        "high_risk_vendors": high_risk_vendors,
        "obligation_rate": obligation_rate,
        "overdue_actions": int(overdue_actions.sum()),
        "open_actions": int(open_actions.sum())
    }
