# 📊 Executive Retail BI Dashboard

An interactive Business Intelligence web application built with **Streamlit** and **Plotly** to monitor retail revenue, profitability, discount erosion, and regional category performance.

## 🔗 Live Application
- **Live Public URL:** `[https://executive-bi-dashboard-befzwuslqjlx7xqmchkrnr.streamlit.app/]`

---

## 🖼️ Dashboard Preview
*(Replace placeholders below with your desktop and mobile screenshots before final submission)*

- **Desktop View:** `![Desktop Dashboard](screenshots/desktop_view.png)`
- **Mobile View:** `![Mobile Dashboard](screenshots/mobile_view.png)`

---

## ✨ Key Features
- **Cached Relative Data Pipeline:** Loads `data/retail_sales.csv` using `pathlib` and `@st.cache_data` with zero hardcoded local paths.
- **4 Interactive Sidebar Filters:** Filter dynamically by Order Date Range, Region, Product Category, and Customer Segment with graceful empty-state handling.
- **Executive KPI Cards:** Tracks Total Revenue, Net Profit, Net Profit Margin, and Average Order Value (AOV) against executive targets.
- **4 Interactive Plotly Visuals:**
  1. **Trend:** Monthly Revenue vs. Net Profit trajectory.
  2. **Comparison:** Grouped Regional performance across Product Categories.
  3. **Relationship:** Discount Rate vs. Profit Margin scatter analysis with break-even threshold.
  4. **Drilldown:** Interactive Sunburst hierarchy (`Region → Category → Sub-Category`).
- **Automated Executive Insights & Export:** Real-time summary callout box and one-click filtered CSV download.

---

## 💡 3 Actionable Business Recommendations

1. **Cap Furniture Discounts at 15% Maximum:**
   - **Finding:** All negative-margin transactions in the dataset occur in the **Furniture** category (`Tables` and `Bookcases`) whenever discounts reach **30%–40%**, turning profitable top-line orders into net losses.
   - **Action:** Enforce an automated approval cap limiting promotional discounts on Tables and Bookcases to **15%** and bundle high-margin Office Supplies to preserve basket value.
2. **Double Down on Enterprise Laptop Contracts in Q4:**
   - **Finding:** **Corporate Technology** orders—specifically **Laptops** and **Smartphones**—generate the highest profit density (`20%–24%` net margin) with strong Q4 seasonal acceleration across North America and Asia Pacific.
   - **Action:** Reallocate Q3/Q4 B2B marketing spend toward corporate hardware refresh campaigns and multi-unit volume incentives at a controlled **5%** discount tier.
3. **Expand High-Margin Accessories Attach Rates in Emerging Regions:**
   - **Finding:** **Technology Accessories** and **Office Storage/Binders** maintain the highest profit margins (`25%–30%`) even at `0%` discount, yet remain under-penetrated in **Middle East & Africa** and **Europe**.
   - **Action:** Introduce checkout cross-sell bundles pairing every Laptop/Smartphone order with Accessories to lift Average Order Value (AOV) above the `$1,200` target.

---

## 🚀 Local Setup & Run

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
