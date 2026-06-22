"""
Interactive Streamlit Dashboard — ReadyNest Corp Product Sales & Performance
Run: streamlit run dashboard.py
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(
    page_title="ReadyNest Sales Dashboard",
    page_icon="chart_with_upwards_trend",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Nunito', sans-serif; }

    .main { background: linear-gradient(160deg, #1a0533 0%, #0d1b2a 60%, #0a2240 100%); }

    .metric-card {
        background: linear-gradient(135deg, #2d1b69, #11164d);
        border: 1px solid rgba(180, 130, 255, 0.25);
        border-radius: 18px;
        padding: 18px 22px;
        color: white;
        margin-bottom: 8px;
        box-shadow: 0 4px 20px rgba(150, 80, 255, 0.15);
        transition: transform 0.2s;
    }
    .metric-card:hover { transform: translateY(-3px); }
    .metric-value { font-size: 1.9rem; font-weight: 800; color: #e0aaff; }
    .metric-label { font-size: 0.82rem; color: #c8b6ff; letter-spacing: 0.05em; }

    h1 { color: #f3d6ff !important; font-weight: 800 !important; letter-spacing: -0.5px; }
    h2, h3 { color: #d4b8ff !important; }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e0847 0%, #0d1b2a 100%) !important;
        border-right: 1px solid rgba(180,130,255,0.2);
    }

    hr { border-color: rgba(180,130,255,0.2) !important; }

    .streamlit-expanderHeader { color: #d4b8ff !important; }

    .badge {
        display: inline-block;
        background: linear-gradient(90deg, #7b2ff7, #e040fb);
        color: white;
        border-radius: 20px;
        padding: 3px 14px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        margin-right: 6px;
    }

    .stDownloadButton > button {
        background: linear-gradient(90deg, #7b2ff7, #e040fb) !important;
        color: white !important;
        border-radius: 20px !important;
        border: none !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    try:
        df = pd.read_csv("data/readynest_sales_clean.csv", parse_dates=["Date"])
    except FileNotFoundError:
        st.error("Clean dataset not found. Run: python cleaning.py  first.")
        st.stop()
    return df


df = load_data()

# ── Sidebar Filters ───────────────────────────────────────────
st.sidebar.markdown("## ReadyNest")
st.sidebar.markdown("<span class='badge'>WEEK 1</span> Data Analytics", unsafe_allow_html=True)
st.sidebar.divider()
st.sidebar.markdown("### Filters")

date_min, date_max = df["Date"].min(), df["Date"].max()
date_range = st.sidebar.date_input(
    "Date Range", value=(date_min, date_max),
    min_value=date_min, max_value=date_max
)

categories = st.sidebar.multiselect(
    "Product Category",
    options=sorted(df["Product_Category"].unique()),
    default=sorted(df["Product_Category"].unique()),
)

regions = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].dropna().unique()),
    default=sorted(df["Region"].dropna().unique()),
)

price_min = float(df["Unit_Price"].min())
price_max = float(df["Unit_Price"].max())
price_range = st.sidebar.slider(
    "Unit Price (Rs.)", min_value=price_min, max_value=price_max,
    value=(price_min, price_max), step=500.0
)

# ── Apply Filters ─────────────────────────────────────────────
if len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start, end = date_min, date_max

mask = (
    df["Date"].between(start, end) &
    df["Product_Category"].isin(categories) &
    df["Region"].isin(regions) &
    df["Unit_Price"].between(price_range[0], price_range[1])
)
fdf = df[mask].copy()

# ── Header ────────────────────────────────────────────────────
st.markdown("# ReadyNest Corp — Sales & Performance Dashboard")
st.markdown(
    f"<span class='badge'>LIVE</span> Showing <b>{len(fdf):,}</b> transactions &nbsp;·&nbsp; "
    f"{start.strftime('%d %b %Y')} to {end.strftime('%d %b %Y')}",
    unsafe_allow_html=True
)
st.divider()

# ── KPI Cards ─────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

total_rev   = fdf["Revenue"].sum()
total_units = fdf["Units_Sold"].sum()
avg_price   = fdf["Unit_Price"].mean()
avg_rating  = fdf["Customer_Rating"].mean()
n_products  = fdf["Product_Name"].nunique()

for col, label, value in zip(
    [k1, k2, k3, k4, k5],
    ["Total Revenue", "Units Sold", "Avg Unit Price", "Avg Rating", "Active Products"],
    [f"Rs.{total_rev/1e6:.2f}M", f"{total_units:,.0f}", f"Rs.{avg_price:,.0f}", f"{avg_rating:.2f} / 5", str(n_products)]
):
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ── Row 1: Monthly Trend + Category Donut ────────────────────
c1, c2 = st.columns([2, 1])

with c1:
    monthly = fdf.groupby(fdf["Date"].dt.to_period("M")).agg(
        Revenue=("Revenue", "sum"), Units=("Units_Sold", "sum")
    ).reset_index()
    monthly["Date"] = monthly["Date"].dt.to_timestamp()

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(
        x=monthly["Date"], y=monthly["Revenue"],
        name="Revenue (Rs.)", fill="tozeroy",
        line=dict(color="#c084fc", width=2),
        fillcolor="rgba(192,132,252,0.15)"
    ), secondary_y=False)
    fig.add_trace(go.Bar(
        x=monthly["Date"], y=monthly["Units"],
        name="Units Sold", marker_color="rgba(244,114,182,0.4)"
    ), secondary_y=True)
    fig.update_layout(title="Monthly Revenue & Units Sold", template="plotly_dark",
                      paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)",
                      legend=dict(orientation="h", y=-0.15))
    fig.update_yaxes(title_text="Revenue (Rs.)", secondary_y=False)
    fig.update_yaxes(title_text="Units Sold", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    cat_rev = fdf.groupby("Product_Category")["Revenue"].sum().reset_index()
    fig2 = px.pie(cat_rev, names="Product_Category", values="Revenue",
                  hole=0.5, title="Revenue by Category",
                  color_discrete_sequence=["#c084fc","#f472b6","#818cf8","#34d399","#fb923c"])
    fig2.update_layout(template="plotly_dark", paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)")
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2: Top Products + Region Heatmap ─────────────────────
c3, c4 = st.columns([1, 1])

with c3:
    top_prod = fdf.groupby("Product_Name")["Revenue"].sum().nlargest(10).reset_index()
    fig3 = px.bar(top_prod, x="Revenue", y="Product_Name", orientation="h",
                  title="Top 10 Products by Revenue",
                  color="Revenue", color_continuous_scale="Purples",
                  text_auto=".2s")
    fig3.update_layout(template="plotly_dark", paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)",
                       yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    pivot = fdf.pivot_table(index="Product_Category", columns="Region",
                            values="Revenue", aggfunc="sum", fill_value=0)
    fig4 = px.imshow(pivot, text_auto=".2s", aspect="auto",
                     color_continuous_scale="YlGnBu",
                     title="Revenue Heatmap: Category x Region")
    fig4.update_layout(template="plotly_dark", paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)")
    st.plotly_chart(fig4, use_container_width=True)

# ── Row 3: Scatter + Correlation ─────────────────────────────
c5, c6 = st.columns([3, 2])

with c5:
    sample = fdf.dropna(subset=["Unit_Price", "Revenue"]).sample(
        min(3000, len(fdf)), random_state=42
    )
    fig5 = px.scatter(sample, x="Unit_Price", y="Revenue",
                      color="Product_Category", size="Units_Sold",
                      hover_data=["Product_Name", "Region", "Customer_Rating"],
                      title="Unit Price vs Revenue (bubble size = units sold)",
                      opacity=0.6, color_discrete_sequence=px.colors.qualitative.Set1)
    fig5.update_layout(template="plotly_dark", paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)")
    st.plotly_chart(fig5, use_container_width=True)

with c6:
    num_cols = ["Unit_Price", "Units_Sold", "Discount_Pct", "Revenue", "Customer_Rating"]
    corr = fdf[num_cols].dropna().corr().round(2)
    fig6 = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r",
                     zmin=-1, zmax=1, title="Correlation Heatmap")
    fig6.update_layout(template="plotly_dark", paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)")
    st.plotly_chart(fig6, use_container_width=True)

# ── Row 4: Quarter & Discount Analysis ───────────────────────
c7, c8 = st.columns(2)

with c7:
    q_data = fdf.groupby(["Quarter", "Product_Category"])["Revenue"].sum().reset_index()
    fig7 = px.bar(q_data, x="Quarter", y="Revenue", color="Product_Category",
                  title="Quarterly Revenue by Category", barmode="group",
                  color_discrete_sequence=px.colors.qualitative.Pastel)
    fig7.update_layout(template="plotly_dark", paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)")
    st.plotly_chart(fig7, use_container_width=True)

with c8:
    fdf2 = fdf.copy()
    fdf2["Discount_Bucket"] = pd.cut(
        fdf2["Discount_Pct"] * 100, bins=[-1, 0, 5, 10, 15, 21],
        labels=["0%", "5%", "10%", "15%", "20%"]
    )
    disc = fdf2.groupby("Discount_Bucket", observed=True).agg(
        Avg_Revenue=("Revenue", "mean"),
        Total_Units=("Units_Sold", "sum")
    ).reset_index()
    fig8 = px.bar(disc, x="Discount_Bucket", y="Avg_Revenue",
                  title="Avg Revenue by Discount Level",
                  color="Avg_Revenue", color_continuous_scale="Oranges",
                  text_auto=".0f")
    fig8.update_layout(template="plotly_dark", paper_bgcolor="rgba(20,10,40,0.0)", plot_bgcolor="rgba(20,10,40,0.0)",
                       coloraxis_showscale=False)
    st.plotly_chart(fig8, use_container_width=True)

# ── Key Insights ──────────────────────────────────────────────
st.divider()
st.markdown("## Key Business Insights")

top_cat   = fdf.groupby("Product_Category")["Revenue"].sum().idxmax()
top_prod2 = fdf.groupby("Product_Name")["Revenue"].sum().idxmax()
top_reg   = fdf.groupby("Region")["Revenue"].sum().idxmax()
best_mo   = fdf.groupby(fdf["Date"].dt.month_name())["Revenue"].sum().idxmax()
disc_corr = fdf[["Discount_Pct", "Revenue"]].dropna().corr().iloc[0, 1]

i1, i2, i3 = st.columns(3)
i1.success(f"**Top Category**: {top_cat} drives the most revenue overall.")
i2.info(f"**Star Product**: {top_prod2} is the single best-selling item.")
i3.warning(f"**Best Region**: {top_reg} leads in regional performance.")

i4, i5, i6 = st.columns(3)
i4.success(f"**Peak Month**: {best_mo} — best time for promotions.")
i5.info(f"**Avg Rating**: {avg_rating:.2f}/5.0 — solid customer satisfaction.")
i6.warning(
    f"**Discount Effect**: corr={disc_corr:.2f} — "
    f"{'discounts boost volume' if disc_corr > 0 else 'high discounts hurt revenue'}."
)

# ── Raw Data Table ────────────────────────────────────────────
st.divider()
with st.expander("View Raw Data (filtered)"):
    st.dataframe(
        fdf.sort_values("Date", ascending=False).head(1000),
        use_container_width=True, height=400
    )
    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("Download Filtered Data (CSV)", csv,
                       "readynest_filtered.csv", "text/csv")

st.divider()
st.markdown(
    "<div style='text-align:center; color:#9d8cff; font-size:0.8rem;'>"
    "ReadyNest Corp &nbsp;·&nbsp; Data Analytics Internship &nbsp;·&nbsp; Week 1 &nbsp;·&nbsp; "
    "Built with Streamlit & Plotly"
    "</div>",
    unsafe_allow_html=True
)
