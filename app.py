
import streamlit as st
import plotly.express as px

from src.data_loader import load_all
from src.analytics import calculate_vendor_kpis
from src.risk_engine import calculate_vendor_risk
from src.remediation_engine import prioritize_remediation_actions
from src.enterprise_validation import validate_enterprise_data
from src.insights_engine import (
    generate_vendor_insights,
    get_vendor_investigation
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Vendor360 AI",
    page_icon="📊",
    layout="wide"
)

st.title("Vendor360 AI")
st.caption(
    "Vendor performance, data quality and remediation intelligence "
    "| Synthetic demonstration data"
)


# --------------------------------------------------
# LOAD DATA AND RUN ENGINES
# --------------------------------------------------

vendors, contracts, actions = load_all()

findings = validate_enterprise_data(
    vendors, contracts, actions
)

kpis = calculate_vendor_kpis(
    vendors, contracts, actions
)

risk_results = calculate_vendor_risk(
    vendors, actions
)

prioritized_actions = prioritize_remediation_actions(
    actions, risk_results
)

vendor_insights = generate_vendor_insights(
    risk_results,
    prioritized_actions
)


# --------------------------------------------------
# DASHBOARD KPI METRICS
# --------------------------------------------------

st.subheader("Enterprise Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Vendors", len(vendors))
c2.metric(
    "Average Performance",
    f"{kpis['average_performance']}/100"
)
c3.metric(
    "Average SLA Compliance",
    f"{kpis['average_sla']}%"
)
c4.metric("Open Actions", kpis["open_actions"])

c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Inherent High-Risk Vendors",
    kpis["high_risk_vendors"]
)
c6.metric(
    "Obligation Completion",
    f"{kpis['obligation_rate']}%"
)
c7.metric("Overdue Actions", kpis["overdue_actions"])
c8.metric("Data-Quality Findings", len(findings))


# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

(
    overview,
    vendor_tab,
    risk_tab,
    quality_tab,
    actions_tab,
    insights_tab,
    investigation_tab
) = st.tabs([
    "Overview",
    "Vendor performance",
    "Vendor risk",
    "Data quality",
    "Remediation actions",
    "AI Vendor Insights",
    "Vendor Investigation"
])


# --------------------------------------------------
# 1. OVERVIEW TAB
# --------------------------------------------------

with overview:

    st.subheader("Vendor Portfolio Overview")

    left, right = st.columns(2)

    with left:

        category_counts = (
            vendors.groupby("category", as_index=False)
            .size()
        )

        st.plotly_chart(
            px.bar(
                category_counts,
                x="category",
                y="size",
                title="Vendors by Category",
                labels={
                    "category": "Vendor Category",
                    "size": "Vendor Count"
                }
            ),
            width="stretch"
        )

    with right:

        st.plotly_chart(
            px.histogram(
                vendors,
                x="performance_score",
                nbins=10,
                title="Vendor Performance Distribution",
                labels={
                    "performance_score": "Performance Score"
                }
            ),
            width="stretch"
        )

    st.divider()

    st.subheader("Portfolio Highlights")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Contracts", len(contracts))
    col2.metric("Total Remediation Actions", len(actions))
    col3.metric("Data Quality Issues", len(findings))

    st.info(
        "All records in this demonstration are synthetic "
        "and do not represent real Deutsche Bank vendors."
    )


# --------------------------------------------------
# 2. VENDOR PERFORMANCE TAB
# --------------------------------------------------

with vendor_tab:

    st.subheader("Vendor Performance Register")

    st.caption(
        "Review vendor performance, SLA compliance and issue counts."
    )

    performance_filter = st.slider(
        "Minimum performance score",
        min_value=0,
        max_value=100,
        value=0
    )

    filtered_vendors = vendors[
        vendors["performance_score"] >= performance_filter
    ].copy()

    st.dataframe(
        filtered_vendors.sort_values(
            "performance_score",
            ascending=True
        ),
        width="stretch",
        hide_index=True
    )

    st.download_button(
        "Download vendor performance report",
        filtered_vendors.to_csv(index=False).encode("utf-8"),
        "vendor_performance_report.csv",
        "text/csv"
    )


# --------------------------------------------------
# 3. VENDOR RISK TAB
# --------------------------------------------------

with risk_tab:

    st.subheader("Vendor Risk Assessment")

    risk_order = ["Critical", "High", "Medium", "Low"]

    risk_counts = (
        risk_results["risk_level"]
        .value_counts()
        .reindex(risk_order, fill_value=0)
        .rename_axis("Risk Level")
        .reset_index(name="Vendor Count")
    )

    left, right = st.columns(2)

    with left:

        st.plotly_chart(
            px.bar(
                risk_counts,
                x="Risk Level",
                y="Vendor Count",
                color="Risk Level",
                title="Vendor Risk Distribution"
            ),
            width="stretch"
        )

    with right:

        st.metric(
            "Critical-Risk Vendors",
            int(
                (risk_results["risk_level"] == "Critical").sum()
            )
        )

        st.metric(
            "High-Risk Vendors",
            int(
                (risk_results["risk_level"] == "High").sum()
            )
        )

        st.metric(
            "Average Vendor Risk Score",
            round(risk_results["risk_score"].mean(), 2)
        )

    st.divider()

    st.subheader("Vendor Risk Register")

    risk_filter = st.multiselect(
        "Filter by risk level",
        risk_order,
        default=risk_order
    )

    filtered_risks = risk_results[
        risk_results["risk_level"].isin(risk_filter)
    ]

    risk_columns = [
        "vendor_id",
        "vendor_name",
        "inherent_risk",
        "performance_score",
        "sla_compliance_pct",
        "open_issues",
        "risk_score",
        "risk_level"
    ]

    st.dataframe(
        filtered_risks[risk_columns],
        width="stretch",
        hide_index=True
    )

    st.download_button(
        "Download vendor risk report",
        filtered_risks.to_csv(index=False).encode("utf-8"),
        "vendor_risk_report.csv",
        "text/csv"
    )


# --------------------------------------------------
# 4. ENTERPRISE DATA QUALITY TAB
# --------------------------------------------------

with quality_tab:

    st.subheader("Enterprise Data Quality Monitoring")

    st.caption(
        "Validation across vendor, contract and remediation datasets."
    )

    total_findings = len(findings)

    severity_order = ["Critical", "High", "Medium", "Low"]

    severity_counts = (
        findings["severity"]
        .value_counts()
        .reindex(severity_order, fill_value=0)
    )

    critical_count = int(severity_counts["Critical"])
    high_count = int(severity_counts["High"])
    medium_count = int(severity_counts["Medium"])
    low_count = int(severity_counts["Low"])

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Findings", total_findings)
    c2.metric("Critical", critical_count)
    c3.metric("High", high_count)
    c4.metric("Medium", medium_count)
    c5.metric("Low", low_count)

    st.divider()

    if findings.empty:

        st.success(
            "No data-quality findings detected across "
            "vendors, contracts and remediation actions."
        )

        st.caption(
            "The current synthetic datasets passed the implemented "
            "validation rules."
        )

    else:

        st.subheader("Data Quality Analysis")

        dataset_counts = (
            findings["dataset"]
            .value_counts()
            .rename_axis("Dataset")
            .reset_index(name="Finding Count")
        )

        severity_chart_data = (
            severity_counts
            .rename_axis("Severity")
            .reset_index(name="Finding Count")
        )

        left, right = st.columns(2)

        with left:

            st.plotly_chart(
                px.bar(
                    dataset_counts,
                    x="Dataset",
                    y="Finding Count",
                    title="Findings by Dataset"
                ),
                width="stretch"
            )

        with right:

            st.plotly_chart(
                px.bar(
                    severity_chart_data,
                    x="Severity",
                    y="Finding Count",
                    color="Severity",
                    title="Findings by Severity",
                    category_orders={
                        "Severity": severity_order
                    }
                ),
                width="stretch"
            )

        st.divider()

        st.subheader("Data Quality Findings Register")

        dataset_options = sorted(
            findings["dataset"].dropna().unique()
        )

        dataset_filter = st.multiselect(
            "Filter by dataset",
            dataset_options,
            default=dataset_options
        )

        severity_filter = st.multiselect(
            "Filter by severity",
            severity_order,
            default=severity_order
        )

        filtered_findings = findings[
            findings["dataset"].isin(dataset_filter)
            & findings["severity"].isin(severity_filter)
        ]

        st.caption(
            f"Showing {len(filtered_findings)} of {total_findings} findings."
        )

        if filtered_findings.empty:

            st.info("No findings match the selected filters.")

        else:

            st.dataframe(
                filtered_findings,
                width="stretch",
                hide_index=True
            )

            st.download_button(
                "Download enterprise data quality report",
                filtered_findings.to_csv(
                    index=False
                ).encode("utf-8"),
                "enterprise_data_quality_report.csv",
                "text/csv"
            )


# --------------------------------------------------
# 5. REMEDIATION ACTIONS TAB
# --------------------------------------------------

with actions_tab:

    st.subheader("Automated Remediation Prioritization")

    st.caption(
        "Prioritize vendor remediation activities using risk, "
        "action priority and overdue status."
    )

    urgent_count = (
        prioritized_actions["remediation_priority"] == "Urgent"
    ).sum()

    high_priority_count = (
        prioritized_actions["remediation_priority"] == "High"
    ).sum()

    overdue_count = int(
        prioritized_actions["is_overdue"].sum()
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Urgent Actions", int(urgent_count))
    col2.metric("High-Priority Actions", int(high_priority_count))
    col3.metric("Overdue Actions", overdue_count)

    st.divider()

    st.subheader("Remediation Priority Distribution")

    priority_order = [
        "Urgent", "High", "Medium", "Low", "Completed"
    ]

    priority_counts = (
        prioritized_actions["remediation_priority"]
        .value_counts()
        .reindex(priority_order, fill_value=0)
        .rename_axis("Priority")
        .reset_index(name="Action Count")
    )

    st.plotly_chart(
        px.bar(
            priority_counts,
            x="Priority",
            y="Action Count",
            color="Priority",
            title="Actions by Remediation Priority"
        ),
        width="stretch"
    )

    st.divider()

    st.subheader("Prioritized Remediation Register")

    priority_filter = st.multiselect(
        "Filter by remediation priority",
        priority_order,
        default=priority_order
    )

    status_options = sorted(
        prioritized_actions["status"].dropna().unique()
    )

    status_filter = st.multiselect(
        "Filter by action status",
        status_options,
        default=status_options
    )

    filtered_actions = prioritized_actions[
        prioritized_actions["remediation_priority"].isin(
            priority_filter
        )
        & prioritized_actions["status"].isin(status_filter)
    ].copy()

    display_columns = [
        "action_id",
        "vendor_id",
        "action_title",
        "owner",
        "priority",
        "status",
        "target_date",
        "risk_level",
        "is_overdue",
        "remediation_score",
        "remediation_priority"
    ]

    st.caption(
        f"Showing {len(filtered_actions)} of "
        f"{len(prioritized_actions)} remediation actions."
    )

    if filtered_actions.empty:

        st.info("No remediation actions match the selected filters.")

    else:

        st.dataframe(
            filtered_actions[display_columns],
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download prioritized remediation report",
            filtered_actions.to_csv(
                index=False
            ).encode("utf-8"),
            "prioritized_remediation_report.csv",
            "text/csv"
        )


# --------------------------------------------------
# 6. AI VENDOR INSIGHTS TAB
# --------------------------------------------------

with insights_tab:

    st.subheader("AI-Powered Vendor Management Insights")

    st.caption(
        "Automatically generated management findings and "
        "recommendations based on vendor risk and remediation data."
    )

    if vendor_insights.empty:

        st.success(
            "No significant risk or remediation concerns "
            "were identified by the current insight rules."
        )

    else:

        critical_insights = (
            vendor_insights["severity"] == "Critical"
        ).sum()

        high_insights = (
            vendor_insights["severity"] == "High"
        ).sum()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Insights", len(vendor_insights))
        col2.metric("Critical Insights", int(critical_insights))
        col3.metric("High Insights", int(high_insights))

        st.divider()

        st.subheader("Key Management Findings")

        for _, insight in vendor_insights.iterrows():

            with st.expander(
                f"{insight['severity']} | {insight['category']}",
                expanded=True
            ):

                st.markdown("**Finding**")
                st.write(insight["finding"])

                st.markdown("**Recommended Management Action**")
                st.info(insight["recommendation"])

        st.divider()

        st.subheader("Vendor Management Insights Register")

        st.dataframe(
            vendor_insights,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download Vendor Insights Report",
            vendor_insights.to_csv(
                index=False
            ).encode("utf-8"),
            "vendor_management_insights.csv",
            "text/csv"
        )

    st.caption(
        "Insights use transparent, rule-based prototype logic "
        "and synthetic demonstration data. They are not generated "
        "by a trained AI model or an official bank risk methodology."
    )


# --------------------------------------------------
# 7. VENDOR INVESTIGATION TAB
# --------------------------------------------------

with investigation_tab:

    st.subheader("Vendor Risk Investigation")

    st.caption(
        "Investigate individual vendor profiles, risk drivers, "
        "contracts and outstanding remediation activities."
    )

    vendor_options = sorted(
        vendors["vendor_id"].dropna().unique()
    )

    if not vendor_options:

        st.warning("No vendors are available for investigation.")

    else:

        selected_vendor_id = st.selectbox(
            "Select a vendor to investigate",
            vendor_options,
            format_func=lambda vendor_id: (
                f"{vendor_id} - "
                f"{vendors.loc[vendors['vendor_id'] == vendor_id, 'vendor_name'].iloc[0]}"
            )
        )

        investigation = get_vendor_investigation(
            selected_vendor_id,
            vendors,
            contracts,
            actions,
            risk_results,
            prioritized_actions
        )

        if investigation is None:

            st.error(
                "Unable to generate an investigation for this vendor."
            )

        else:

            vendor = investigation["vendor"]
            risk = investigation["risk"]

            st.divider()

            st.subheader(
                f"Vendor Profile: {vendor['vendor_name']}"
            )

            profile_col1, profile_col2, profile_col3 = st.columns(3)

            profile_col1.metric(
                "Vendor ID",
                vendor["vendor_id"]
            )

            profile_col2.metric(
                "Category",
                vendor["category"]
            )

            profile_col3.metric(
                "Inherent Risk",
                vendor["inherent_risk"]
            )

            st.divider()

            st.subheader("Performance and Risk Summary")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Performance",
                f"{risk['performance_score']}/100"
            )

            c2.metric(
                "SLA Compliance",
                f"{risk['sla_compliance_pct']}%"
            )

            c3.metric(
                "Risk Score",
                risk["risk_score"]
            )

            c4.metric(
                "Risk Classification",
                risk["risk_level"]
            )

            st.caption(
                f"Reported open issues: {risk['open_issues']}"
            )

            st.divider()

            st.subheader("Risk Score Breakdown")

            st.plotly_chart(
                px.bar(
                    investigation["breakdown"],
                    x="Risk Component",
                    y="Points",
                    title="Contribution to Vendor Risk Score",
                    text="Points"
                ),
                width="stretch"
            )

            st.caption(
                "Risk component points are calculated using this "
                "project's prototype risk-scoring formula."
            )

            st.divider()

            st.subheader("Why Is This Vendor Classified This Way?")

            if investigation["reasons"]:

                for reason in investigation["reasons"]:
                    st.warning(reason)

            else:

                st.info(
                    "No individual risk triggers were identified."
                )

            st.divider()

            st.subheader("Recommended Follow-up Actions")

            if investigation["recommendations"]:

                for recommendation in investigation["recommendations"]:
                    st.info(recommendation)

            else:

                st.success(
                    "No additional follow-up recommendations."
                )

            st.divider()

            st.subheader("Associated Contracts")

            vendor_contracts = investigation["contracts"]

            if vendor_contracts.empty:

                st.info("No contracts found for this vendor.")

            else:

                st.dataframe(
                    vendor_contracts,
                    width="stretch",
                    hide_index=True
                )

            st.divider()

            st.subheader("Remediation Activities")

            vendor_actions = investigation["actions"]

            if vendor_actions.empty:

                st.info(
                    "No remediation activities found for this vendor."
                )

            else:

                st.dataframe(
                    vendor_actions,
                    width="stretch",
                    hide_index=True
                )

            st.metric(
                "Overdue Actions for This Vendor",
                len(investigation["overdue_actions"])
            )

            if not investigation["overdue_actions"].empty:

                st.markdown("**Overdue Action Details**")

                st.dataframe(
                    investigation["overdue_actions"],
                    width="stretch",
                    hide_index=True
                )

            # Build a complete downloadable investigation report.

            report_parts = [
                "VENDOR360 AI - VENDOR INVESTIGATION REPORT",
                "=" * 55,
                "",
                "VENDOR PROFILE",
                "-" * 30,
                vendor.to_string(),
                "",
                "RISK ASSESSMENT",
                "-" * 30,
                risk.to_string(),
                "",
                "RISK SCORE BREAKDOWN",
                "-" * 30,
                investigation["breakdown"].to_string(index=False),
                "",
                "RISK DRIVERS",
                "-" * 30,
                "\n".join(
                    f"- {reason}"
                    for reason in investigation["reasons"]
                ),
                "",
                "RECOMMENDED FOLLOW-UP ACTIONS",
                "-" * 30,
                "\n".join(
                    f"- {recommendation}"
                    for recommendation in investigation["recommendations"]
                ),
                "",
                "ASSOCIATED CONTRACTS",
                "-" * 30,
                vendor_contracts.to_string(index=False),
                "",
                "REMEDIATION ACTIVITIES",
                "-" * 30,
                vendor_actions.to_string(index=False),
                "",
                "OVERDUE REMEDIATION ACTIVITIES",
                "-" * 30,
                investigation["overdue_actions"].to_string(index=False),
                "",
                "NOTE: This report uses synthetic demonstration data "
                "and prototype risk-scoring rules. It is not an official "
                "bank assessment."
            ]

            report_text = "\n".join(report_parts)

            st.divider()

            st.download_button(
                "Download Complete Vendor Investigation Report",
                report_text.encode("utf-8"),
                f"{selected_vendor_id}_investigation_report.txt",
                "text/plain"
            )


# --------------------------------------------------
# END OF APPLICATION
# --------------------------------------------------
