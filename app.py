from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# -----------------------------------------------------------------------------
# Page Configuration (Responsive for Desktop & Mobile)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom subtle CSS for KPI cards and executive callout polish
st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background-color: #161B26;
        border: 1px solid #262E3F;
        padding: 16px 20px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Data Loading via Relative Path + Caching
# -----------------------------------------------------------------------------
DATA_PATH = Path(__file__).parent / "data" / "retail_sales.csv"


@st.cache_data
def load_data(file_path: Path) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df["Month"] = df["Order_Date"].dt.to_period("M").astype(str)
    df["Profit_Margin"] = (df["Profit"] / df["Sales"]) * 100
    return df


if not DATA_PATH.exists():
    st.error(f"Dataset not found at `{DATA_PATH}`. Ensure `data/retail_sales.csv` exists.")
    st.stop()

raw_df = load_data(DATA_PATH)

# -----------------------------------------------------------------------------
# Sidebar Filters (4 Interactive Filters)
# -----------------------------------------------------------------------------
st.sidebar.header("Dashboard Filters")
st.sidebar.caption("Slice executive KPIs and visuals in real time.")

min_date = raw_df["Order_Date"].min().date()
max_date = raw_df["Order_Date"].max().date()

date_range = st.sidebar.date_input(
    "1. Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

all_regions = sorted(raw_df["Region"].unique().tolist())
selected_regions = st.sidebar.multiselect(
    "2. Region",
    options=all_regions,
    default=all_regions,
)

all_categories = sorted(raw_df["Category"].unique().tolist())
selected_categories = st.sidebar.multiselect(
    "3. Product Category",
    options=all_categories,
    default=all_categories,
)

all_segments = sorted(raw_df["Segment"].unique().tolist())
selected_segments = st.sidebar.multiselect(
    "4. Customer Segment",
    options=all_segments,
    default=all_segments,
)

# Handle incomplete date selection while user is picking start/end date
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered_df = raw_df[
    (raw_df["Order_Date"].dt.date >= start_date)
    & (raw_df["Order_Date"].dt.date <= end_date)
    & (raw_df["Region"].isin(selected_regions))
    & (raw_df["Category"].isin(selected_categories))
    & (raw_df["Segment"].isin(selected_segments))
].copy()

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.title("📊 Executive Retail BI Dashboard")
st.caption(
    f"Performance Overview | Period: **{start_date}** to **{end_date}** "
    f"| Active Records: **{len(filtered_df):,}** of {len(raw_df):,}"
)

# -----------------------------------------------------------------------------
# Empty-State Handling
# -----------------------------------------------------------------------------
if filtered_df.empty:
    st.warning(
        "**No records match your current filter selection.**\n\n"
        "Try selecting at least one **Region**, **Product Category**, and **Customer Segment**, "
        "or widen the **Order Date Range** in the sidebar."
    )
    st.stop()

# -----------------------------------------------------------------------------
# KPI Metric Cards (4 KPIs with Targets & Deltas)
# -----------------------------------------------------------------------------
total_revenue = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
profit_margin = (total_profit / total_revenue) * 100 if total_revenue > 0 else 0.0
avg_order_value = filtered_df["Sales"].mean()

# Executive benchmark targets
TARGET_MARGIN = 15.0
TARGET_AOV = 1200.0
# Proportional revenue & profit targets scaled by selected record count
scale_factor = len(filtered_df) / len(raw_df)
target_revenue = 78000.0 * scale_factor
target_profit = 12500.0 * scale_factor

rev_delta = ((total_revenue - target_revenue) / target_revenue) * 100 if target_revenue else 0
prof_delta = ((total_profit - target_profit) / target_profit) * 100 if target_profit else 0
margin_delta = profit_margin - TARGET_MARGIN
aov_delta = avg_order_value - TARGET_AOV

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric(
    label="Total Revenue",
    value=f"${total_revenue:,.0f}",
    delta=f"{rev_delta:+.1f}% vs Target",
)
kpi2.metric(
    label="Net Profit",
    value=f"${total_profit:,.0f}",
    delta=f"{prof_delta:+.1f}% vs Target",
)
kpi3.metric(
    label="Net Profit Margin",
    value=f"{profit_margin:.1f}%",
    delta=f"{margin_delta:+.1f}% vs {TARGET_MARGIN:.0f}% Target",
)
kpi4.metric(
    label="Avg Order Value (AOV)",
    value=f"${avg_order_value:,.0f}",
    delta=f"${aov_delta:+,.0f} vs ${TARGET_AOV:,.0f} Target",
)

st.divider()

# -----------------------------------------------------------------------------
# Automated Insight Callout
# -----------------------------------------------------------------------------
top_region = filtered_df.groupby("Region")["Sales"].sum().idxmax()
top_region_sales = filtered_df.groupby("Region")["Sales"].sum().max()

top_subcat = filtered_df.groupby("Sub_Category")["Profit"].sum().idxmax()
top_subcat_profit = filtered_df.groupby("Sub_Category")["Profit"].sum().max()

high_disc = filtered_df[filtered_df["Discount"] >= 0.25]
low_disc = filtered_df[filtered_df["Discount"] < 0.25]

if not high_disc.empty and not low_disc.empty:
    high_disc_margin = (high_disc["Profit"].sum() / high_disc["Sales"].sum()) * 100
    low_disc_margin = (low_disc["Profit"].sum() / low_disc["Sales"].sum()) * 100
    discount_note = (
        f"Orders with **≥25% discount** ({len(high_disc)} orders) averaged a **{high_disc_margin:.1f}% margin** "
        f"compared to **{low_disc_margin:.1f}%** on standard-discount orders."
    )
else:
    discount_note = "Current slice contains uniform discount tiers with stable unit economics."

st.info(
    f"**Automated Executive Insight:** **{top_region}** leads revenue at **${top_region_sales:,.0f}**, "
    f"while **{top_subcat}** is the highest profit driver (**${top_subcat_profit:,.0f}** net profit). "
    f"{discount_note}"
)

# -----------------------------------------------------------------------------
# Row 1 of Interactive Plotly Visuals: Trend + Comparison
# -----------------------------------------------------------------------------
col_trend, col_comp = st.columns(2)

with col_trend:
    st.subheader("1. Monthly Revenue & Profit Trend")
    monthly_df = (
        filtered_df.groupby("Month", as_index=False)[["Sales", "Profit"]]
        .sum()
        .sort_values("Month")
    )
    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=monthly_df["Month"],
            y=monthly_df["Sales"],
            mode="lines+markers",
            name="Revenue ($)",
            line=dict(color="#38BDF8", width=3),
            fill="tozeroy",
            fillcolor="rgba(56, 189, 248, 0.12)",
        )
    )
    fig_trend.add_trace(
        go.Scatter(
            x=monthly_df["Month"],
            y=monthly_df["Profit"],
            mode="lines+markers",
            name="Net Profit ($)",
            line=dict(color="#34D399", width=3),
        )
    )
    fig_trend.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=20, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
        yaxis_title="USD ($)",
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with col_comp:
    st.subheader("2. Regional Performance by Category")
    comp_df = (
        filtered_df.groupby(["Region", "Category"], as_index=False)[["Sales", "Profit"]]
        .sum()
    )
    fig_comp = px.bar(
        comp_df,
        x="Region",
        y="Sales",
        color="Category",
        barmode="group",
        text_auto=".2s",
        color_discrete_sequence=["#38BDF8", "#818CF8", "#F472B6"],
        hover_data={"Profit": ":$,.2f", "Sales": ":$,.2f"},
    )
    fig_comp.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=20, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis_title="Revenue ($)",
        xaxis_title="",
    )
    st.plotly_chart(fig_comp, use_container_width=True)

# -----------------------------------------------------------------------------
# Row 2 of Interactive Plotly Visuals: Relationship + Hierarchical Drilldown
# -----------------------------------------------------------------------------
col_rel, col_drill = st.columns(2)

with col_rel:
    st.subheader("3. Discount Rate vs. Profit Margin")
    fig_rel = px.scatter(
        filtered_df,
        x="Discount",
        y="Profit_Margin",
        size="Sales",
        color="Category",
        hover_name="Sub_Category",
        hover_data={"Order_ID": True, "Sales": ":$,.2f", "Profit": ":$,.2f", "Discount": ":.0%"},
        color_discrete_sequence=["#38BDF8", "#818CF8", "#F472B6"],
    )
    fig_rel.add_hline(
        y=0,
        line_dash="dash",
        line_color="#F87171",
        annotation_text="Break-Even (0% Margin)",
        annotation_position="bottom left",
    )
    fig_rel.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis_tickformat=".0%",
        yaxis_title="Profit Margin (%)",
        xaxis_title="Discount Rate",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_rel, use_container_width=True)

with col_drill:
    st.subheader("4. Revenue & Margin Drilldown (Click to Zoom)")
    fig_drill = px.sunburst(
        filtered_df,
        path=["Region", "Category", "Sub_Category"],
        values="Sales",
        color="Profit_Margin",
        color_continuous_scale="RdYlGn",
        color_continuous_midpoint=10,
        hover_data={"Sales": ":$,.0f", "Profit_Margin": ":.1f"},
    )
    fig_drill.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=20, b=10),
        coloraxis_colorbar=dict(title="Margin %"),
    )
    st.plotly_chart(fig_drill, use_container_width=True)

# -----------------------------------------------------------------------------
# Filtered Data Preview & CSV Export
# -----------------------------------------------------------------------------
st.divider()
export_col1, export_col2 = st.columns([3, 1])

with export_col1:
    with st.expander("View Filtered Transaction Records"):
        display_df = filtered_df.copy()
        display_df["Order_Date"] = display_df["Order_Date"].dt.strftime("%Y-%m-%d")
        display_df["Profit_Margin"] = display_df["Profit_Margin"].round(1)
        st.dataframe(display_df, use_container_width=True, hide_index=True)

with export_col2:
    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered CSV",
        data=csv_bytes,
        file_name="filtered_executive_bi_data.csv",
        mime="text/csv",
        use_container_width=True,
    )
