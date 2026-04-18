# E-Commerce Sales Analysis

End-to-end exploratory data analysis on 2 years of e-commerce sales data. Covers revenue trends, product performance, regional breakdowns, and customer segmentation using the RFM model.

## Key Analyses

- **Sales Trends** — Monthly and year-over-year revenue with growth metrics
- **Category & Product Performance** — Top products, revenue share by category
- **Regional Analysis** — Revenue heatmap across regions and categories
- **RFM Segmentation** — Customers segmented into Champions, Loyal, At Risk, and Lost
- **Seasonality** — Year-on-year monthly comparison to identify peak periods

## Tech Stack

Python · Pandas · NumPy · Matplotlib · Seaborn · Plotly

## Project Structure

```
ecommerce-sales-analysis/
├── notebooks/
│   └── sales_analysis.ipynb   # Full EDA notebook
├── data/
│   └── sales_data.csv         # Generated on first run
└── requirements.txt
```

## Getting Started

```bash
# Install dependencies
pip install -r requirements.txt

# Launch the notebook
jupyter notebook notebooks/sales_analysis.ipynb
```

The notebook generates the dataset automatically on the first cell — no external data download needed.

## Sample Insights

- Electronics drives ~40% of revenue despite being 25% of orders (highest AOV)
- Champions segment (top RFM) generates disproportionate revenue — strong loyalty programme opportunity
- Clear Q4 revenue spike across both years — seasonal demand planning is critical
