# Vendor360 AI - Vendor Risk & Performance Intelligence

An interactive vendor management dashboard built using Python, Streamlit, Pandas and Plotly.

## Important
Independent portfolio project using synthetic demonstration data. Not affiliated with Deutsche Bank or any other financial institution.

## Key Features
- Enterprise overview and vendor KPI monitoring.
- Vendor performance and SLA compliance analytics.
- Explainable vendor risk scoring and classification.
- Enterprise data quality validation.
- Remediation action prioritization.
- Rule-based vendor management insights.
- Individual vendor risk investigation and downloadable reports.

## Technology Stack
- Python, Streamlit, Pandas, Plotly, pytest, Git and GitHub.

## Demonstration Dataset
- 30 synthetic vendors
- 60 synthetic contracts
- 80 synthetic remediation actions

## Run Locally
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py

## Run Tests
python -m pytest -v
14 automated tests currently passing.

## Limitations
Risk scoring is a prototype rule-based calculation, not a validated institutional risk model. Insights are deterministic rules, not a trained ML model or external LLM.

## Author
Nikita Manjul
GitHub: https://github.com/nikitam2612
LinkedIn: https://www.linkedin.com/in/nikita-manjul-b44692297
