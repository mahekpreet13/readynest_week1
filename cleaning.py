"""
Data Cleaning Script — ReadyNest Corp Sales Dataset
Handles: missing values, duplicates, type standardization, outlier flagging
"""
import pandas as pd
import numpy as np
import os

RAW_PATH = "data/readynest_sales.csv"
CLEAN_PATH = "data/readynest_sales_clean.csv"


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"Loaded  : {df.shape[0]} rows × {df.shape[1]} cols")
    return df


def report_quality(df: pd.DataFrame, label: str = "") -> None:
    print(f"\n--- Quality report {label} ---")
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if missing.empty:
        print("  No missing values.")
    else:
        print(f"  Missing values:\n{missing.to_string()}")
    print(f"  Duplicate rows : {df.duplicated().sum()}")


def clean(df: pd.DataFrame) -> pd.DataFrame:
    report_quality(df, "BEFORE")
    df = df.copy()  # avoid SettingWithCopyWarning on caller's frame

    # 1. Parse date
    df["Date"] = pd.to_datetime(df["Date"])

    # 2. Drop exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    print(f"\n  Dropped {before - len(df)} duplicate rows.")

    # 3. Cast numeric columns
    df["Units_Sold"] = pd.to_numeric(df["Units_Sold"], errors="coerce")
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")

    # 4. Fill missing Revenue from Unit_Price × Units_Sold × (1 - Discount_Pct)
    mask = df["Revenue"].isna()
    df.loc[mask, "Revenue"] = (
        df.loc[mask, "Unit_Price"]
        * df.loc[mask, "Units_Sold"]
        * (1 - df.loc[mask, "Discount_Pct"])
    ).round(2)

    # 5. Fill missing Units_Sold with category median
    df["Units_Sold"] = df.groupby("Product_Category")["Units_Sold"].transform(
        lambda x: x.fillna(x.median())
    )

    # 6. Fill missing Region with mode
    mode_region = df["Region"].mode()[0]
    df["Region"] = df["Region"].fillna(mode_region)

    # 7. Standardize text columns
    for col in ["Product_Name", "Product_Category", "Region"]:
        df[col] = df[col].str.strip().str.title()

    # 8. Derive Month, Quarter, Year columns
    df["Month"] = df["Date"].dt.month_name()
    df["Quarter"] = "Q" + df["Date"].dt.quarter.astype(str)
    df["Year"] = df["Date"].dt.year

    # 9. Flag revenue outliers (IQR method) — keep but mark
    Q1 = df["Revenue"].quantile(0.25)
    Q3 = df["Revenue"].quantile(0.75)
    IQR = Q3 - Q1
    df["Is_Outlier"] = (df["Revenue"] < Q1 - 1.5 * IQR) | (df["Revenue"] > Q3 + 1.5 * IQR)

    report_quality(df, "AFTER")
    return df


def descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    numeric_cols = ["Unit_Price", "Units_Sold", "Discount_Pct", "Revenue", "Customer_Rating"]
    stats = df[numeric_cols].agg(["count", "mean", "median", "std", "min", "max"]).T
    stats.columns = ["Count", "Mean", "Median", "Std_Dev", "Min", "Max"]
    stats = stats.round(2)
    print("\n=== Descriptive Statistics ===")
    print(stats.to_string())
    return stats


if __name__ == "__main__":
    df_raw = load_data(RAW_PATH)
    df_clean = clean(df_raw)
    stats = descriptive_stats(df_clean)

    df_clean.to_csv(CLEAN_PATH, index=False)
    stats.to_csv("output/descriptive_stats.csv")
    print(f"\nClean data saved → {CLEAN_PATH}")
    print("Stats saved      → output/descriptive_stats.csv")
