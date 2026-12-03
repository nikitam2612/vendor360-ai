import pandas as pd
from src.validation import validate_vendors

def test_duplicate_vendor_ids_are_flagged():
    df = pd.DataFrame([
        {"vendor_id":"V001","vendor_name":"A","category":"IT","inherent_risk":"High","relationship_status":"Active","performance_score":90,"sla_compliance_pct":95,"open_issues":1},
        {"vendor_id":"V001","vendor_name":"B","category":"IT","inherent_risk":"Low","relationship_status":"Active","performance_score":80,"sla_compliance_pct":90,"open_issues":2},
    ])
    findings = validate_vendors(df)
    assert (findings["issue"] == "Duplicate vendor ID").sum() == 2

def test_out_of_range_performance_is_flagged():
    df = pd.DataFrame([{"vendor_id":"V002","vendor_name":"A","category":"IT","inherent_risk":"High","relationship_status":"Active","performance_score":120,"sla_compliance_pct":95,"open_issues":1}])
    findings = validate_vendors(df)
    assert ((findings["field"] == "performance_score") & (findings["issue"] == "Value outside 0–100 range")).any()
