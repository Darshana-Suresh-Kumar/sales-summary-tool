"""
Sales Data Summary Tool
Requirements: pandas (and builtin csv is available)
Install: pip install pandas

This script reads a sales CSV with columns:
Date,Product,Quantity,Price

It computes:
- Revenue per row (Quantity * Price)
- Total revenue
- Most-sold product (by quantity)
- Top N products by revenue or quantity
- Average daily sales (by revenue)
- Revenue per product and per month
- Exports a summary CSV (sales_summary.csv)

Usage:
python sales_summary_tool.py
"""

import sys
import csv
from pathlib import Path
from datetime import datetime

import pandas as pd

DEFAULT_INPUT = "sales.csv"
DEFAULT_OUTPUT = "sales_summary.csv"


def load_sales(filepath: str) -> pd.DataFrame:
    """Load sales CSV into a DataFrame and do basic cleaning/parsing."""
    p = Path(filepath)
    if not p.exists():
        raise FileNotFoundError(f"Input file not found: {filepath}")

    # Read with pandas (ensure Date parsed)
    df = pd.read_csv(filepath)

    # Basic validation
    expected = {"Date", "Product", "Quantity", "Price"}
    if not expected.issubset(df.columns):
        raise ValueError(f"CSV must contain columns: {expected}. Found: {list(df.columns)}")

    # Parse Date column
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    if df["Date"].isna().any():
        raise ValueError("One or more Date values could not be parsed. Use YYYY-MM-DD format.")

    # Ensure numeric columns
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    if df[["Quantity", "Price"]].isna().any().any():
        raise ValueError("Quantity and Price must be numeric.")

    # Compute Revenue column
    df["Revenue"] = df["Quantity"] * df["Price"]

    return df


def compute_overview(df: pd.DataFrame) -> dict:
    """Compute main summary stats and return as dict."""
    total_revenue = df["Revenue"].sum()
    total_quantity = df["Quantity"].sum()
    avg_daily_revenue = df.groupby(df["Date"].dt.date)["Revenue"].sum().mean()
    days_count = df["Date"].dt.date.nunique()

    # Most sold product by quantity
    qty_by_product = df.groupby("Product")["Quantity"].sum().sort_values(ascending=False)
    most_sold_product = qty_by_product.index[0] if not qty_by_product.empty else None
    most_sold_qty = qty_by_product.iloc[0] if not qty_by_product.empty else 0

    # Best product by revenue
    revenue_by_product = df.groupby("Product")["Revenue"].sum().sort_values(ascending=False)
    best_product_revenue = revenue_by_product.index[0] if not revenue_by_product.empty else None
    best_product_revenue_val = revenue_by_product.iloc[0] if not revenue_by_product.empty else 0

    overview = {
        "total_revenue": float(total_revenue),
        "total_quantity": int(total_quantity),
        "average_daily_revenue": float(avg_daily_revenue) if not pd.isna(avg_daily_revenue) else 0.0,
        "days_counted": int(days_count),
        "most_sold_product": str(most_sold_product),
        "most_sold_qty": int(most_sold_qty),
        "best_product_by_revenue": str(best_product_revenue),
        "best_product_revenue": float(best_product_revenue_val),
    }
    return overview


def top_n_products(df: pd.DataFrame, n=5, by="Revenue") -> pd.DataFrame:
    """Return top n products by 'Revenue' or 'Quantity'."""
    if by not in {"Revenue", "Quantity"}:
        raise ValueError("by must be 'Revenue' or 'Quantity'")
    grouped = df.groupby("Product")[[by]].sum().sort_values(by=by, ascending=False)
    return grouped.head(n).reset_index()


def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return aggregated revenue and quantity per month (YYYY-MM)."""
    df = df.copy()
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    grouped = df.groupby("Month").agg(
        total_revenue=pd.NamedAgg(column="Revenue", aggfunc="sum"),
        total_quantity=pd.NamedAgg(column="Quantity", aggfunc="sum"),
    ).reset_index()
    return grouped


def save_summary_csv(df: pd.DataFrame, filepath: str):
    """Save dataframe to CSV (utf-8, index False)."""
    df.to_csv(filepath, index=False)
    print(f"Saved summary to {filepath}")


def interactive_cli(input_file: str = DEFAULT_INPUT, output_file: str = DEFAULT_OUTPUT):
    """Simple menu-driven CLI for exploration and export."""
    try:
        df = load_sales(input_file)
    except Exception as e:
        print(f"Error loading sales file: {e}")
        sys.exit(1)

    print("\nLoaded sales data:")
    print(f"Rows: {len(df)}, Period: {df['Date'].min().date()} to {df['Date'].max().date()}")
    print("-" * 40)

    while True:
        print("\nChoose an option:")
        print("1) Show overview summary")
        print("2) Show top 5 products by revenue")
        print("3) Show top 5 products by quantity")
        print("4) Show monthly summary")
        print("5) Show raw data (first 10 rows)")
        print("6) Export summary CSV (sales_summary.csv)")
        print("0) Exit")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            overview = compute_overview(df)
            print("\nOverview:")
            for k, v in overview.items():
                print(f" - {k}: {v}")
        elif choice == "2":
            print("\nTop 5 products by Revenue:")
            print(top_n_products(df, n=5, by="Revenue").to_string(index=False))
        elif choice == "3":
            print("\nTop 5 products by Quantity:")
            print(top_n_products(df, n=5, by="Quantity").to_string(index=False))
        elif choice == "4":
            print("\nMonthly summary (Revenue, Quantity):")
            print(monthly_summary(df).to_string(index=False))
        elif choice == "5":
            print("\nFirst 10 rows of data:")
            print(df.head(10).to_string(index=False))
        elif choice == "6":
            # Compose a combined summary DataFrame to export
            overview = compute_overview(df)
            by_product = df.groupby("Product").agg(
                total_quantity=pd.NamedAgg(column="Quantity", aggfunc="sum"),
                total_revenue=pd.NamedAgg(column="Revenue", aggfunc="sum"),
            ).reset_index().sort_values("total_revenue", ascending=False)

            monthly = monthly_summary(df)

            # We'll write three CSVs (main summary + by product + monthly)
            base = Path(output_file).with_suffix("")
            save_summary_csv(by_product, f"{base}_by_product.csv")
            save_summary_csv(monthly, f"{base}_by_month.csv")

            # Write a small overview file using csv module (human-friendly)
            overview_file = f"{base}_overview.csv"
            with open(overview_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["metric", "value"])
                for k, v in overview.items():
                    writer.writerow([k, v])
            print(f"Saved overview to {overview_file}")
            print("Export complete.")
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    # Allow optional CLI args: input_file output_file
    input_file = DEFAULT_INPUT
    output_file = DEFAULT_OUTPUT
    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]

    interactive_cli(input_file, output_file)
