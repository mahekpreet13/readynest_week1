"""Generate a realistic ReadyNest Corp product sales dataset."""
import pandas as pd
import numpy as np
import os

np.random.seed(42)

CATEGORIES = ["Electronics", "Furniture", "Clothing", "Groceries", "Sports"]
PRODUCTS = {
    "Electronics": ["Laptop Pro", "SmartWatch X", "Wireless Earbuds", "4K Monitor", "Tablet Z"],
    "Furniture":   ["Ergonomic Chair", "Standing Desk", "Bookshelf", "Sofa Set", "Coffee Table"],
    "Clothing":    ["Winter Jacket", "Running Shoes", "Casual T-Shirt", "Denim Jeans", "Formal Suit"],
    "Groceries":   ["Organic Oats", "Premium Coffee", "Almond Milk", "Mixed Nuts", "Green Tea"],
    "Sports":      ["Yoga Mat", "Dumbbells Set", "Cycling Helmet", "Tennis Racket", "Jump Rope"],
}
REGIONS = ["North", "South", "East", "West", "Central"]
PRICES = {
    "Laptop Pro": 85000, "SmartWatch X": 22000, "Wireless Earbuds": 8500, "4K Monitor": 32000, "Tablet Z": 45000,
    "Ergonomic Chair": 18000, "Standing Desk": 25000, "Bookshelf": 6500, "Sofa Set": 42000, "Coffee Table": 9000,
    "Winter Jacket": 4500, "Running Shoes": 3200, "Casual T-Shirt": 800, "Denim Jeans": 2200, "Formal Suit": 7500,
    "Organic Oats": 350, "Premium Coffee": 950, "Almond Milk": 280, "Mixed Nuts": 620, "Green Tea": 420,
    "Yoga Mat": 1200, "Dumbbells Set": 3800, "Cycling Helmet": 2500, "Tennis Racket": 4200, "Jump Rope": 450,
}

rows = []
dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")

for date in dates:
    n_orders = np.random.randint(8, 25)
    for _ in range(n_orders):
        cat = np.random.choice(CATEGORIES, p=[0.30, 0.20, 0.20, 0.15, 0.15])
        product = np.random.choice(PRODUCTS[cat])
        region = np.random.choice(REGIONS)
        base_price = PRICES[product]
        price = round(base_price * np.random.uniform(0.9, 1.1), 2)
        units = np.random.randint(1, 15)
        discount = round(np.random.choice([0, 5, 10, 15, 20], p=[0.5, 0.2, 0.15, 0.1, 0.05]) / 100, 2)
        revenue = round(price * units * (1 - discount), 2)

        # Inject ~3% missing values
        if np.random.rand() < 0.03:
            revenue = np.nan
        if np.random.rand() < 0.02:
            region = np.nan
        if np.random.rand() < 0.01:
            units = np.nan

        rows.append({
            "Date": date.strftime("%Y-%m-%d"),
            "Product_Name": product,
            "Product_Category": cat,
            "Region": region,
            "Unit_Price": price,
            "Units_Sold": units,
            "Discount_Pct": discount,
            "Revenue": revenue,
            "Customer_Rating": round(np.random.uniform(2.5, 5.0), 1),
        })

df = pd.DataFrame(rows)

# Inject ~1% duplicates
dup_idx = np.random.choice(df.index, size=int(len(df) * 0.01), replace=False)
df = pd.concat([df, df.loc[dup_idx]], ignore_index=True)

out_path = os.path.join(os.path.dirname(__file__), "readynest_sales.csv")
df.to_csv(out_path, index=False)
print(f"Dataset saved → {out_path}  ({len(df)} rows, {df.shape[1]} columns)")
