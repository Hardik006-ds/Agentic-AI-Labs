"""Creates a SYNTHETIC orders dataset for a bottomwear D2C brand (no real customer data)."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 400

products = {
    "Cargo Pants": 1799, "Joggers": 1299, "Straight Fit Jeans": 1999,
    "Shorts": 899, "Wide-Leg Trousers": 1699, "Track Pants": 1099,
}
cities = ["Delhi", "Mumbai", "Bengaluru", "Pune", "Hyderabad", "Jaipur", "Chandigarh", "Kolkata"]
sizes = ["28", "30", "32", "34", "36"]
payments = ["UPI", "Card", "COD", "Wallet"]

customer_ids = [f"C{str(i).zfill(3)}" for i in range(1, 261)]
dates = pd.to_datetime("2026-05-01") + pd.to_timedelta(rng.integers(0, 180, N), unit="D")

rows = []
for i in range(N):
    product = rng.choice(list(products))
    size = rng.choice(sizes, p=[0.12, 0.28, 0.30, 0.20, 0.10])
    quantity = int(rng.choice([1, 2, 3], p=[0.75, 0.2, 0.05]))
    unit_price = products[product]
    discount = int(rng.choice([0, 10, 15, 20], p=[0.5, 0.2, 0.2, 0.1]))
    order_value = round(quantity * unit_price * (1 - discount / 100))
    # returns are more likely for some sizes and for COD (makes the analysis interesting)
    p_return = 0.10 + (0.12 if size in ("28", "36") else 0) + (0.05 if product == "Wide-Leg Trousers" else 0)
    payment = rng.choice(payments, p=[0.45, 0.25, 0.22, 0.08])
    if payment == "COD":
        p_return += 0.05
    rows.append({
        "order_id": f"ORD{1000 + i}", "order_date": dates[i].date().isoformat(),
        "customer_id": rng.choice(customer_ids), "city": rng.choice(cities),
        "product": product, "size": size, "quantity": quantity, "unit_price": unit_price,
        "discount_pct": discount, "order_value": order_value, "payment_mode": payment,
        "returned": "Yes" if rng.random() < p_return else "No",
    })

df = pd.DataFrame(rows)

# a few deliberate problems so that the cleaning actions have something to find
df.loc[rng.choice(N, 12, replace=False), "size"] = np.nan
df.loc[rng.choice(N, 8, replace=False), "payment_mode"] = np.nan
df.loc[rng.choice(N, 6, replace=False), "city"] = np.nan
for idx, q in zip([10, 77, 190], [25, 30, 20]):            # bulk orders
    df.loc[idx, ["quantity", "order_value"]] = [q, q * df.loc[idx, "unit_price"]]
df.loc[250, ["unit_price", "order_value"]] = [17990, 17990]  # price typo (extra zero)

df.to_csv("data/orders.csv", index=False)
print("Saved data/orders.csv with", len(df), "rows")
