"""Feature contract shared by training (notebook) and serving (API).

Raw input : loan_format, quarter (latest observed, e.g. "2024Q3"),
            arrears_history (5 quarterly counts of accounts in arrears, OLDEST first, newest = quarter),
            over180_share, b91_180_growth
Model input (FEATURE_ORDER): 4 quarterly growth rates (newest first), b91_180_growth, over180_share, is_btl
"""
import re

FEATURE_ORDER = ["growth_t", "growth_t1", "growth_t2", "growth_t3", "b91_180_growth", "over180_share", "is_btl"]
FORMATS = ("PDH", "BTL")
VERSION = "arrears-features-v1"
_QUARTER = re.compile(r"^(\d{4})Q([1-4])$")


def next_quarter(quarter: str) -> str:
    m = _QUARTER.match(quarter)
    if not m:
        raise ValueError(f"quarter must look like 2024Q3, got {quarter!r}")
    y, n = int(m.group(1)), int(m.group(2))
    return f"{y + 1}Q1" if n == 4 else f"{y}Q{n + 1}"


def encode_one(rec: dict) -> list:
    h = [float(v) for v in rec["arrears_history"]]
    if len(h) != 5:
        raise ValueError("arrears_history needs exactly 5 quarterly values, oldest first")
    if min(h) <= 0:
        raise ValueError("arrears counts must be positive")
    fmt = rec["loan_format"]
    if fmt not in FORMATS:
        raise ValueError(f"unknown loan_format: {fmt!r}")
    growth = [h[4] / h[3] - 1, h[3] / h[2] - 1, h[2] / h[1] - 1, h[1] / h[0] - 1]
    return growth + [float(rec["b91_180_growth"]), float(rec["over180_share"]), 1.0 if fmt == "BTL" else 0.0]


def encode(records) -> list:
    return [encode_one(r) for r in records]


def record_from_row(row: dict) -> dict:
    """Training-table row (Sprint 1 schema) -> API request body. Used by the notebook and tests only."""
    tq = str(row["target_quarter"])
    y, n = int(tq[:4]), int(tq[-1])
    quarter = f"{y - 1}Q4" if n == 1 else f"{y}Q{n - 1}"
    hist = [row["arrears_total_lag4"], row["arrears_total_lag3"], row["arrears_total_lag2"],
            row["arrears_total_lag1"], row["arrears_total"]]
    return {"loan_format": row["loan_format"], "quarter": quarter, "arrears_history": [float(v) for v in hist],
            "over180_share": float(row["over180_share"]), "b91_180_growth": float(row["b91_180_growth"])}
