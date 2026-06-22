"""
EDA Script — ReadyNest Corp Sales Dataset
Produces: histograms, box plots, scatter plots, correlation heatmap, bar/line charts
All plots saved to output/plots/
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")
PLOT_DIR = "output/plots"
os.makedirs(PLOT_DIR, exist_ok=True)


def save(fig, name: str) -> None:
    path = os.path.join(PLOT_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved → {path}")


def univariate_histograms(df: pd.DataFrame) -> None:
    print("\n[Univariate] Histograms...")
    cols = ["Revenue", "Units_Sold", "Unit_Price", "Customer_Rating"]
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("Univariate Analysis — Histograms", fontsize=14, fontweight="bold")
    for ax, col in zip(axes.flat, cols):
        sns.histplot(df[col].dropna(), kde=True, ax=ax, color="steelblue")
        ax.set_title(col)
        ax.set_xlabel("")
    fig.tight_layout()
    save(fig, "01_histograms.png")


def univariate_boxplots(df: pd.DataFrame) -> None:
    print("[Univariate] Box plots...")
    cols = ["Revenue", "Units_Sold", "Unit_Price", "Customer_Rating"]
    fig, axes = plt.subplots(1, 4, figsize=(16, 5))
    fig.suptitle("Univariate Analysis — Box Plots", fontsize=14, fontweight="bold")
    for ax, col in zip(axes, cols):
        sns.boxplot(y=df[col].dropna(), ax=ax, color="lightcoral")
        ax.set_title(col)
    fig.tight_layout()
    save(fig, "02_boxplots.png")


def category_bar(df: pd.DataFrame) -> None:
    print("[Bivariate] Revenue by Category...")
    cat_rev = df.groupby("Product_Category")["Revenue"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(cat_rev.index, cat_rev.values, color=sns.color_palette("Set2", len(cat_rev)))
    ax.set_title("Total Revenue by Product Category", fontsize=13, fontweight="bold")
    ax.set_ylabel("Revenue (₹)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                f"₹{bar.get_height()/1e6:.2f}M", ha="center", fontsize=9)
    fig.tight_layout()
    save(fig, "03_revenue_by_category.png")


def monthly_trend(df: pd.DataFrame) -> None:
    print("[Trend] Monthly Revenue line chart...")
    monthly = df.groupby(df["Date"].dt.to_period("M"))["Revenue"].sum().reset_index()
    monthly["Date"] = monthly["Date"].dt.to_timestamp()
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(monthly["Date"], monthly["Revenue"], marker="o", color="steelblue", linewidth=2)
    ax.fill_between(monthly["Date"], monthly["Revenue"], alpha=0.15, color="steelblue")
    ax.set_title("Monthly Revenue Trend (2024)", fontsize=13, fontweight="bold")
    ax.set_ylabel("Revenue (₹)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))
    ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%b"))
    fig.tight_layout()
    save(fig, "04_monthly_trend.png")


def scatter_price_revenue(df: pd.DataFrame) -> None:
    print("[Bivariate] Scatter — Price vs Revenue...")
    sample = df.dropna(subset=["Unit_Price", "Revenue"]).sample(min(2000, len(df)), random_state=1)
    fig, ax = plt.subplots(figsize=(9, 6))
    cats = sample["Product_Category"].unique()
    palette = dict(zip(cats, sns.color_palette("Set1", len(cats))))
    for cat, grp in sample.groupby("Product_Category"):
        ax.scatter(grp["Unit_Price"], grp["Revenue"], label=cat,
                   alpha=0.5, s=20, color=palette[cat])
    ax.set_xlabel("Unit Price (₹)")
    ax.set_ylabel("Revenue (₹)")
    ax.set_title("Unit Price vs Revenue (by Category)", fontsize=13, fontweight="bold")
    ax.legend(title="Category", fontsize=8)
    fig.tight_layout()
    save(fig, "05_scatter_price_revenue.png")


def correlation_heatmap(df: pd.DataFrame) -> None:
    print("[Bivariate] Correlation heatmap...")
    num_df = df[["Unit_Price", "Units_Sold", "Discount_Pct", "Revenue", "Customer_Rating"]].dropna()
    corr = num_df.corr()
    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0,
                square=True, linewidths=0.5, ax=ax)
    ax.set_title("Correlation Heatmap", fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "06_correlation_heatmap.png")


def top_products_bar(df: pd.DataFrame) -> None:
    print("[Visualization] Top 10 products by revenue...")
    top = df.groupby("Product_Name")["Revenue"].sum().nlargest(10).sort_values()
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = sns.color_palette("Blues_d", len(top))
    bars = ax.barh(top.index, top.values, color=colors)
    ax.set_title("Top 10 Products by Total Revenue", fontsize=13, fontweight="bold")
    ax.set_xlabel("Revenue (₹)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))
    for bar in bars:
        ax.text(bar.get_width() * 1.005, bar.get_y() + bar.get_height() / 2,
                f"₹{bar.get_width()/1e6:.2f}M", va="center", fontsize=8)
    fig.tight_layout()
    save(fig, "07_top_products.png")


def region_pie(df: pd.DataFrame) -> None:
    print("[Visualization] Revenue by Region...")
    reg = df.groupby("Region")["Revenue"].sum()
    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        reg.values, labels=reg.index, autopct="%1.1f%%",
        colors=sns.color_palette("pastel"), startangle=140,
        wedgeprops={"edgecolor": "white"}
    )
    ax.set_title("Revenue Share by Region", fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "08_region_pie.png")


def discount_impact(df: pd.DataFrame) -> None:
    print("[Visualization] Discount impact on revenue...")
    df2 = df.copy()
    df2["Discount_Bucket"] = pd.cut(
        df2["Discount_Pct"] * 100, bins=[-1, 0, 5, 10, 15, 21],
        labels=["0%", "5%", "10%", "15%", "20%"]
    )
    avg_rev = df2.groupby("Discount_Bucket", observed=True)["Revenue"].mean()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(avg_rev.index.astype(str), avg_rev.values,
           color=sns.color_palette("YlOrRd", len(avg_rev)))
    ax.set_title("Average Revenue by Discount Level", fontsize=13, fontweight="bold")
    ax.set_xlabel("Discount %")
    ax.set_ylabel("Avg Revenue (₹)")
    fig.tight_layout()
    save(fig, "09_discount_impact.png")


def extract_insights(df: pd.DataFrame) -> None:
    print("\n" + "=" * 60)
    print("  KEY BUSINESS INSIGHTS — ReadyNest Corp")
    print("=" * 60)

    total_rev = df["Revenue"].sum()
    top_cat = df.groupby("Product_Category")["Revenue"].sum().idxmax()
    top_cat_share = df.groupby("Product_Category")["Revenue"].sum().max() / total_rev * 100
    top_product = df.groupby("Product_Name")["Revenue"].sum().idxmax()
    top_region = df.groupby("Region")["Revenue"].sum().idxmax()
    best_month = df.groupby(df["Date"].dt.month_name())["Revenue"].sum().idxmax()
    avg_rating = df["Customer_Rating"].mean()
    corr_discount = df[["Discount_Pct", "Revenue"]].dropna().corr().iloc[0, 1]

    insights = [
        f"1. TOTAL REVENUE: ₹{total_rev/1e6:.2f}M generated across 2024.",
        f"2. TOP CATEGORY: '{top_cat}' leads with {top_cat_share:.1f}% of total revenue.",
        f"3. STAR PRODUCT: '{top_product}' is the single highest-revenue product.",
        f"4. BEST REGION: '{top_region}' region contributes the most to overall sales.",
        f"5. PEAK MONTH: '{best_month}' recorded the highest monthly revenue — ideal for promotions.",
        f"6. CUSTOMER SATISFACTION: Average rating {avg_rating:.2f}/5.0 — strong brand loyalty.",
        f"7. DISCOUNT EFFECT: Correlation between discount % and revenue = {corr_discount:.2f} "
        f"({'positive — discounts drive volume' if corr_discount > 0 else 'negative — discounts reduce per-order revenue'}).",
    ]

    for insight in insights:
        print(f"  {insight}")

    with open("output/insights.txt", "w") as f:
        f.write("KEY BUSINESS INSIGHTS — ReadyNest Corp\n")
        f.write("=" * 60 + "\n")
        for line in insights:
            f.write(line + "\n")

    print("\n  Insights saved → output/insights.txt")


if __name__ == "__main__":
    print("Loading clean dataset...")
    df = pd.read_csv("data/readynest_sales_clean.csv", parse_dates=["Date"])
    print(f"  Shape: {df.shape}")

    univariate_histograms(df)
    univariate_boxplots(df)
    category_bar(df)
    monthly_trend(df)
    scatter_price_revenue(df)
    correlation_heatmap(df)
    top_products_bar(df)
    region_pie(df)
    discount_impact(df)
    extract_insights(df)

    print("\nAll EDA plots saved to output/plots/")
