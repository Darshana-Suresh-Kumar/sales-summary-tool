# Sales Data Summary Tool

A lightweight Python utility that reads `sales.csv` and produces quick summaries using **pandas**.

## Features
- Computes revenue per row (`Quantity * Price`)
- Total revenue and total quantity sold
- Top products by revenue or quantity
- Monthly revenue & quantity summaries
- Exports summaries to CSV:
  - `sales_summary_by_product.csv`
  - `sales_summary_by_month.csv`
  - `sales_summary_overview.csv`

## Requirements
- Python 3.8+
- pandas

## Usage
1. Place `sales.csv` in the same folder as `sales_summary_tool.py`.  
   CSV columns must be: `Date,Product,Quantity,Price` (Date format: `YYYY-MM-DD`).
2. Install pandas:
   ```bash
   pip install pandas
