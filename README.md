# ReadyNest Corp — Dataset Analysis & Reporting (Week 1 Task)

## Project Structure

```
task1/
├── data/
│   ├── generate_data.py          # Generates sample ReadyNest sales dataset
│   ├── readynest_sales.csv       # Raw dataset (5,851 rows × 9 columns)
│   └── readynest_sales_clean.csv # Cleaned dataset
├── output/
│   ├── descriptive_stats.csv     # Mean, median, std dev, min, max
│   ├── insights.txt              # 7 key business insights
│   └── plots/                    # All EDA charts (9 PNG files)
├── cleaning.py                   # Data cleaning script
├── eda.py                        # EDA + static visualizations
├── dashboard.py                  # Interactive Streamlit dashboard
└── requirements.txt
```

## Setup & Run

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Generate dataset
python3 data/generate_data.py

# 3. Clean data + compute stats
python3 cleaning.py

# 4. Run EDA (saves 9 plots to output/plots/)
python3 eda.py

# 5. Launch interactive dashboard
streamlit run dashboard.py
```

## Dataset

Simulated ReadyNest Corp product sales data for 2024:

| Column | Description |
|---|---|
| Date | Transaction date (2024-01-01 to 2024-12-31) |
| Product_Name | Name of the product sold |
| Product_Category | Electronics / Furniture / Clothing / Groceries / Sports |
| Region | North / South / East / West / Central |
| Unit_Price | Price per unit (₹) |
| Units_Sold | Quantity sold per transaction |
| Discount_Pct | Discount applied (0–20%) |
| Revenue | Net revenue after discount |
| Customer_Rating | Rating given by customer (2.5–5.0) |

## Data Cleaning Steps

1. Parsed date column to `datetime`
2. Removed 57 duplicate rows (~1%)
3. Filled missing Revenue using `Unit_Price × Units_Sold × (1 - Discount_Pct)`
4. Filled missing Units_Sold with **category median**
5. Filled missing Region with **mode**
6. Standardized text columns (title case, stripped whitespace)
7. Derived `Month`, `Quarter`, `Year` columns
8. Flagged revenue outliers using **IQR method**

## EDA Charts

| File | Description |
|---|---|
| 01_histograms.png | Distribution of Revenue, Units, Price, Rating |
| 02_boxplots.png | Box plots for outlier visibility |
| 03_revenue_by_category.png | Bar chart — total revenue per category |
| 04_monthly_trend.png | Line chart — monthly revenue trend |
| 05_scatter_price_revenue.png | Scatter — Unit Price vs Revenue by category |
| 06_correlation_heatmap.png | Pearson correlation matrix |
| 07_top_products.png | Horizontal bar — Top 10 products |
| 08_region_pie.png | Pie chart — revenue by region |
| 09_discount_impact.png | Bar chart — avg revenue by discount bucket |

## Key Business Insights

1. **Total Revenue**: ₹693.99M generated across 2024
2. **Top Category**: Electronics leads with 68.2% of revenue
3. **Star Product**: Laptop Pro is the highest-grossing product
4. **Best Region**: Central region drives the most sales
5. **Peak Month**: May — ideal for campaigns and promotions
6. **Customer Satisfaction**: Avg rating 3.74/5.0
7. **Discount Effect**: Low correlation (−0.02) — discounts don't significantly boost per-order revenue

## Interactive Dashboard Features

- Date range, category, region, and price sliders
- KPI cards (Total Revenue, Units Sold, Avg Price, Rating, Active Products)
- Monthly revenue + units line/bar combo chart
- Category donut chart
- Top 10 products horizontal bar
- Category × Region revenue heatmap
- Price vs Revenue scatter (bubble = units sold)
- Correlation heatmap
- Quarterly revenue by category
- Discount level analysis
- Raw data table with CSV download

## Tech Stack

- **Python** — Pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit

