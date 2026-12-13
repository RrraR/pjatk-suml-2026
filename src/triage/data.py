from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

DEFAULT_DATA_PATH = Path("data/raw/tickets_en.parquet")
REQUIRED_COLUMNS = ("subject", "body", "queue", "priority")

def load_tickets(path: Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    if path.suffix == ".csv":
        return pd.read_csv(path)

    raise ValueError(f"Invalid file format: {path}")


def prepare_tickets(df: pd.DataFrame) -> pd.DataFrame:
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    work = df.copy()
    if "language" in df.columns:
        work = work[work["language"] == "en"]

    subject = work["subject"].fillna("").astype(str).str.strip()
    body = work["body"].fillna("").astype(str).str.strip()
    work["text"] = (subject + " " + body).str.replace(r"\s+", " ", regex=True).str.strip()

    work = work.dropna(subset=["queue", "priority"])
    work["queue"] = work["queue"].astype(str).str.strip()
    work["priority"] = work["priority"].astype(str).str.strip().str.lower()

    work = work[(work["text"] != "") & (work["queue"] != "") & (work["priority"] != "")]
    return work[["text", "queue", "priority"]].reset_index(drop=True)

def split_tickets(df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42) -> tuple[pd.DataFrame, pd.DataFrame]:
    min_class_count = df["queue"].value_counts().min()
    stratify = df["queue"] if min_class_count >= 2 else None
    train_df, test_df = train_test_split(df, test_size=test_size, random_state=random_state, stratify=stratify)
    return train_df.reset_index(drop=True), test_df.reset_index(drop=True)