"""
D2C Brand Analytics API (Lab 3)
A FastAPI service that analyses orders of an online bottomwear brand.
Data: data/orders.csv (synthetic, no real customer data)
"""
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="D2C Brand Analytics API",
    description="Sales analysis, data quality checks and customer segmentation for an online bottomwear brand.",
    version="1.0.0",
)

DATA_FILE = Path(__file__).parent / "data" / "orders.csv"
NUMERIC_COLUMNS = ["quantity", "unit_price", "discount_pct", "order_value"]
GROUP_COLUMNS = ["size", "product", "city", "payment_mode"]


def load_data() -> pd.DataFrame:
    """Read the CSV file. Raise a clear error if it is missing."""
    if not DATA_FILE.exists():
        raise HTTPException(status_code=500, detail="Dataset not found. Run generate_data.py first.")
    df = pd.read_csv(DATA_FILE, dtype={"size": str})
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


# ---------------------------------------------------------------- 1. Home (GET)
@app.get("/", tags=["Home"])
def home():
    """Welcome message and a list of the available endpoints."""
    return {
        "message": "Welcome to the D2C Brand Analytics API",
        "docs": "/docs",
        "endpoints": ["/sales-summary", "/top-products", "/return-rate", "/missing-values",
                      "/detect-outliers (POST)", "/segment-customers (POST)"],
    }


# ---------------------------------------------------------------- 2. Sales summary (GET)
@app.get("/sales-summary", tags=["Sales analysis"])
def sales_summary(city: str | None = Query(default=None, description="Optional city filter, e.g. Delhi")):
    """Total revenue, number of orders and average order value (optionally for one city)."""
    df = load_data()
    if city:
        df = df[df["city"].str.lower() == city.lower()]
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No orders found for city '{city}'.")
    return {
        "city": city or "All cities",
        "total_orders": int(len(df)),
        "total_revenue": int(df["order_value"].sum()),
        "average_order_value": round(float(df["order_value"].mean()), 2),
        "units_sold": int(df["quantity"].sum()),
    }


# ---------------------------------------------------------------- 3. Top products (GET)
@app.get("/top-products", tags=["Sales analysis"])
def top_products(limit: int = Query(default=3, ge=1, le=6, description="How many products to show (1 to 6)")):
    """Best-selling products ranked by revenue."""
    df = load_data()
    grouped = (df.groupby("product")
                 .agg(revenue=("order_value", "sum"), units=("quantity", "sum"))
                 .sort_values("revenue", ascending=False)
                 .head(limit)
                 .reset_index())
    return {"top_products": grouped.to_dict(orient="records")}


# ---------------------------------------------------------------- 4. Custom action: return rate (GET)
@app.get("/return-rate", tags=["Custom actions"])
def return_rate(by: str = Query(default="size", description="Group by: size, product, city or payment_mode")):
    """Percentage of orders returned, grouped by size, product, city or payment mode."""
    if by not in GROUP_COLUMNS:
        raise HTTPException(status_code=400, detail=f"'by' must be one of {GROUP_COLUMNS}.")
    df = load_data().dropna(subset=[by])          # rows with a missing value cannot be grouped
    df["is_returned"] = (df["returned"] == "Yes").astype(int)
    grouped = (df.groupby(by)["is_returned"]
                 .agg(orders="count", returns="sum")
                 .reset_index())
    grouped["return_rate_pct"] = (grouped["returns"] / grouped["orders"] * 100).round(1)
    grouped = grouped.sort_values("return_rate_pct", ascending=False)
    worst = grouped.iloc[0]
    return {
        "grouped_by": by,
        "highest_return_rate": {by: str(worst[by]), "return_rate_pct": float(worst["return_rate_pct"])},
        "results": grouped.to_dict(orient="records"),
    }


# ---------------------------------------------------------------- 5. Custom action: missing values (GET)
@app.get("/missing-values", tags=["Custom actions"])
def missing_values():
    """Count and percentage of missing values in every column (data quality check)."""
    df = load_data()
    counts = df.isnull().sum()
    report = {col: {"missing": int(n), "percent": round(n / len(df) * 100, 2)}
              for col, n in counts.items() if n > 0}
    return {"total_rows": int(len(df)), "columns_with_missing_values": report}


# ---------------------------------------------------------------- 6. Custom action: outliers (POST)
class OutlierRequest(BaseModel):
    column: str = Field(description="Numeric column: quantity, unit_price, discount_pct or order_value",
                        examples=["order_value"])
    multiplier: float = Field(default=1.5, gt=0, le=5, description="IQR multiplier (1.5 is standard)")


@app.post("/detect-outliers", tags=["Custom actions"])
def detect_outliers(request: OutlierRequest):
    """Find unusual values in a column using the IQR method (Q1 - k*IQR to Q3 + k*IQR)."""
    if request.column not in NUMERIC_COLUMNS:
        raise HTTPException(status_code=400, detail=f"column must be one of {NUMERIC_COLUMNS}.")
    df = load_data()
    q1, q3 = df[request.column].quantile(0.25), df[request.column].quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - request.multiplier * iqr, q3 + request.multiplier * iqr
    outliers = df[(df[request.column] < lower) | (df[request.column] > upper)]
    return {
        "column": request.column,
        "lower_limit": round(float(lower), 2),
        "upper_limit": round(float(upper), 2),
        "outlier_count": int(len(outliers)),
        "outlier_orders": outliers[["order_id", "product", request.column]].head(10).to_dict(orient="records"),
    }


# ---------------------------------------------------------------- 7. Custom action: customer segments (POST)
class SegmentRequest(BaseModel):
    loyal_min_orders: int = Field(default=3, ge=2, le=20, description="Orders needed to count as Loyal")
    inactive_days: int = Field(default=90, ge=7, le=365, description="Days without an order to count as inactive")


@app.post("/segment-customers", tags=["Custom actions"])
def segment_customers(request: SegmentRequest):
    """Group customers into segments using RFM: Recency (days since last order), Frequency (orders), Monetary (spend)."""
    df = load_data()
    today = df["order_date"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("customer_id").agg(
        recency=("order_date", lambda d: (today - d.max()).days),
        frequency=("order_id", "count"),
        monetary=("order_value", "sum"),
    )

    def label(row):
        active = row["recency"] <= request.inactive_days
        if row["frequency"] >= request.loyal_min_orders and active:
            return "Loyal"
        if row["frequency"] >= 2 and not active:
            return "At Risk"
        if row["frequency"] == 1 and active:
            return "New"
        if row["frequency"] == 1:
            return "One-time (lapsed)"
        return "Regular"

    rfm["segment"] = rfm.apply(label, axis=1)
    summary = (rfm.groupby("segment")
                  .agg(customers=("monetary", "count"), avg_spend=("monetary", "mean"))
                  .round(0).reset_index())
    return {"total_customers": int(len(rfm)), "segments": summary.to_dict(orient="records")}
