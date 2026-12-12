"""
Python side of the system: checks the user's request and prepares the FACTS.
The agents never calculate or guess numbers. They only reason about this brief,
which is computed from data/orders.csv (synthetic data, same dataset as Labs 3 and 4).
"""
import re
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).parent / "data" / "orders.csv"


def load_orders() -> pd.DataFrame:
    df = pd.read_csv(DATA_FILE, dtype={"size": str})
    df["is_returned"] = (df["returned"] == "Yes").astype(int)
    return df


def validate_request(request: str, df: pd.DataFrame) -> str | None:
    """Return an error message if the request is unusable, otherwise None."""
    if not request or not request.strip():
        return "The request is empty. Please describe what you want, for example: 'Why is size 36 returned so often?'"
    if len(request.split()) < 3:
        return ("The request is too short to understand. Please write a full sentence, "
                "for example: 'Plan to reduce returns for Wide-Leg Trousers'.")
    match = re.search(r"\bsize\s+(\d+)\b", request, flags=re.IGNORECASE)
    if match:
        valid_sizes = sorted(df["size"].dropna().unique(), key=int)
        if match.group(1) not in valid_sizes:
            return f"Size {match.group(1)} does not exist in the data. Available sizes: {', '.join(valid_sizes)}."
    return None


def _rate(frame: pd.DataFrame, column: str, top: int = 6) -> str:
    grouped = frame.dropna(subset=[column]).groupby(column)["is_returned"].agg(["count", "mean"])
    grouped = grouped.sort_values("mean", ascending=False).head(top)
    return "\n".join(f"  {name}: {row['mean'] * 100:.1f}% returned ({int(row['count'])} orders)"
                     for name, row in grouped.iterrows())


def build_brief(request: str, df: pd.DataFrame) -> str:
    """Facts for the agents. If the request mentions a size or product, add a focused section."""
    lines = [f"Total orders: {len(df)}",
             f"Overall return rate: {df['is_returned'].mean() * 100:.1f}%",
             "Return rate by size:", _rate(df, "size"),
             "Return rate by product:", _rate(df, "product"),
             "Return rate by city (highest 4):", _rate(df, "city", top=4),
             "Return rate by payment mode:", _rate(df, "payment_mode")]

    focus = None
    match = re.search(r"\bsize\s+(\d+)\b", request, flags=re.IGNORECASE)
    if match:
        focus = ("size", match.group(1))
    else:
        for product in df["product"].unique():
            if product.lower() in request.lower():
                focus = ("product", product)
    if focus:
        column, value = focus
        subset = df[df[column] == value]
        other = "product" if column == "size" else "size"
        lines += [f"FOCUS: {column} {value} ({len(subset)} orders, "
                  f"{subset['is_returned'].mean() * 100:.1f}% returned)",
                  f"  Inside this {column}, return rate by {other}:", _rate(subset, other, top=4)]
    lines.append("Note: this is a small synthetic dataset, so treat patterns as indicators, not proof.")
    return "\n".join(lines)
