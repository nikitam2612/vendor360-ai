from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

def load_dataset(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    return pd.read_csv(path)

def load_all():
    vendors = load_dataset("vendors.csv")
    contracts = load_dataset("contracts.csv")
    actions = load_dataset("remediation_actions.csv")
    contracts["contract_start"] = pd.to_datetime(contracts["contract_start"], errors="coerce")
    contracts["contract_end"] = pd.to_datetime(contracts["contract_end"], errors="coerce")
    actions["target_date"] = pd.to_datetime(actions["target_date"], errors="coerce")
    return vendors, contracts, actions
