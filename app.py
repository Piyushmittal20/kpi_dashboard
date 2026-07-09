"""
app.py
KPI Dashboard — Streamlit + Plotly + TextBlob
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.sentiment_analysis import add_sentiment_columns

# ---------------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="KPI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# STYLE (glassmorphism-inspired dark theme)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    }
    .kpi-card {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 16px;
        padding: 20px;
        backdrop-filter: blur(10px);
        text-align: center;
    }
    .kpi-card h2 {
        color: #ffffff;
        font-size: 28px;
        margin: 0;
    }
    .kpi-card p {
        color: #cfcfe8;
        margin: 0;
        font-size: 14px;
    }
    section[data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.04);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# DATA LOADING
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/sample_data.csv", parse_dates=["order_date"])
    df = add_sentiment_columns(df, text_col="customer_feedback")
    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "data/sample_data.csv not found. Run `python generate_data.py` first "
        "(see README.md) to create the sample dataset, then restart the app."
    )
    st.stop()

# ---------------------------------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------------------------------
st.sidebar.title("🔍 Filters")

date_min, date_max = df["order_date"].min(), df["order_date"].max()
date_range = st.sidebar.date_input(
    "Order Date Range", value=(date_min, date_max), min_value=date_min, max_value=date_max
)

regions = st.sidebar.multiselect(
    "Region", options=sorted(df["region"].unique()), default=sorted(df["region"].unique())
)
products = st.sidebar.multiselect(
    "Product", options=sorted(df["product"].unique()), default=sorted(df["product"].unique())
)
channels = st.sidebar.multiselect(
    "Channel", options=sorted(df["channel"].unique()), default=sorted(df["channel"].unique())
)

if len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_date, end_date = date_min, date_max

mask = (
    (df["order_date"] >= start_date)
    & (df["order_date"] <= end_date)
    & (df["region"].isin(regions))
    & (df["product"].isin(products))
    & (df["channel"].isin(channels))
)
fdf = df.loc[mask]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(fdf)}** of {len(df)} orders")

# ---------------------------------------------------------------------------
# HEADER
# ---------------------------------------------------------------------------
st.title("📊 KPI Dashboard")
st.caption("Sales performance & customer sentiment — Streamlit · Plotly · TextBlob")

if fdf.empty:
    st.warning("No data matches the current filters. Adjust filters in the sidebar.")
    st.stop()

# ---------------------------------------------------------------------------
# KPI CARDS
# ---------------------------------------------------------------------------
total_revenue = fdf["revenue"].sum()
total_profit = fdf["profit"].sum()
margin_pct = (total_profit / total_revenue * 100) if total_revenue else 0
total_orders = len(fdf)
avg_order_value = total_revenue / total_orders if total_orders else 0
avg_satisfaction = fdf["customer_satisfaction"].mean()
avg_sentiment = fdf["sentiment_score"].mean()
positive_pct = (fdf["sentiment_label"] == "Positive").mean() * 100

col1, col2, col3, col4 = st.columns(4)
col5, col6, col7, col8 = st.columns(4)

def kpi_card(col, label, value):
    with col:
        st.markdown(
            f"""<div class="kpi-card"><h2>{value}</h2><p>{label}</p></div>""",
            unsafe_allow_html=True,
        )

kpi_card(col1, "Total Revenue", f"₹{total_revenue:,.0f}")
kpi_card(col2, "Total Profit", f"₹{total_profit:,.0f}")
kpi_card(col3, "Profit Margin", f"{margin_pct:.1f}%")
kpi_card(col4, "Total Orders", f"{total_orders:,}")
kpi_card(col5, "Avg Order Value", f"₹{avg_order_value:,.0f}")
kpi_card(col6, "Avg Satisfaction", f"{avg_satisfaction:.1f} / 5")
kpi_card(col7, "Avg Sentiment", f"{avg_sentiment:+.2f}")
kpi_card(col8, "% Positive Feedback", f"{positive_pct:.0f}%")

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# TABS
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Sales Trends", "🌍 Regional & Product", "💬 Sentiment Analysis", "🗂️ Raw Data"]
)

# ---- TAB 1: SALES TRENDS ----
with tab1:
    c1, c2 = st.columns(2)

    with c1:
        daily = fdf.groupby(fdf["order_date"].dt.to_period("W")).agg(
            revenue=("revenue", "sum"), profit=("profit", "sum")
        ).reset_index()
        daily["order_date"] = daily["order_date"].dt.start_time

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily["order_date"], y=daily["revenue"],
                                  mode="lines+markers", name="Revenue",
                                  line=dict(color="#7f5af0", width=3)))
        fig.add_trace(go.Scatter(x=daily["order_date"], y=daily["profit"],
                                  mode="lines+markers", name="Profit",
                                  line=dict(color="#2cb67d", width=3)))
        fig.update_layout(title="Weekly Revenue vs Profit", template="plotly_dark",
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        channel_rev = fdf.groupby("channel")["revenue"].sum().reset_index()
        fig2 = px.pie(channel_rev, names="channel", values="revenue", hole=0.5,
                       title="Revenue Share by Channel",
                       color_discrete_sequence=px.colors.sequential.Purples_r)
        fig2.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

    monthly = fdf.groupby(fdf["order_date"].dt.to_period("M")).agg(
        orders=("order_id", "count"), revenue=("revenue", "sum")
    ).reset_index()
    monthly["order_date"] = monthly["order_date"].dt.strftime("%b %Y")
    fig3 = px.bar(monthly, x="order_date", y="orders", title="Monthly Order Volume",
                   color="revenue", color_continuous_scale="Viridis")
    fig3.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig3, use_container_width=True)

# ---- TAB 2: REGIONAL & PRODUCT ----
with tab2:
    c1, c2 = st.columns(2)

    with c1:
        region_rev = fdf.groupby("region")["revenue"].sum().reset_index().sort_values("revenue")
        fig4 = px.bar(region_rev, x="revenue", y="region", orientation="h",
                       title="Revenue by Region", color="revenue",
                       color_continuous_scale="Plasma")
        fig4.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig4, use_container_width=True)

    with c2:
        prod_perf = fdf.groupby("product").agg(
            revenue=("revenue", "sum"), profit=("profit", "sum")
        ).reset_index()
        fig5 = px.scatter(prod_perf, x="revenue", y="profit", size="revenue",
                           color="product", title="Product Revenue vs Profit",
                           size_max=50)
        fig5.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig5, use_container_width=True)

    heat = fdf.pivot_table(index="region", columns="product", values="revenue",
                            aggfunc="sum", fill_value=0)
    fig6 = px.imshow(heat, text_auto=".0f", title="Region x Product Revenue Heatmap",
                      color_continuous_scale="Magma", aspect="auto")
    fig6.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig6, use_container_width=True)

# ---- TAB 3: SENTIMENT ANALYSIS ----
with tab3:
    c1, c2 = st.columns(2)

    with c1:
        sentiment_counts = fdf["sentiment_label"].value_counts().reset_index()
        sentiment_counts.columns = ["sentiment", "count"]
        color_map = {"Positive": "#2cb67d", "Neutral": "#f5a623", "Negative": "#e63946"}
        fig7 = px.pie(sentiment_counts, names="sentiment", values="count", hole=0.45,
                       title="Overall Sentiment Distribution",
                       color="sentiment", color_discrete_map=color_map)
        fig7.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig7, use_container_width=True)

    with c2:
        fig8 = px.histogram(fdf, x="sentiment_score", nbins=30,
                             title="Sentiment Polarity Distribution",
                             color_discrete_sequence=["#7f5af0"])
        fig8.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig8, use_container_width=True)

    sentiment_by_product = fdf.groupby("product")["sentiment_score"].mean().reset_index()
    fig9 = px.bar(sentiment_by_product, x="product", y="sentiment_score",
                   title="Average Sentiment Score by Product",
                   color="sentiment_score", color_continuous_scale="RdYlGn")
    fig9.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig9, use_container_width=True)

    st.subheader("💬 Live Sentiment Analyzer")
    st.caption("Type any feedback text below to see TextBlob's sentiment score in real time.")
    user_text = st.text_area("Enter feedback text", placeholder="e.g. The delivery was late but the product quality is great.")
    if user_text.strip():
        from utils.sentiment_analysis import get_sentiment_score, get_sentiment_label
        score = get_sentiment_score(user_text)
        label = get_sentiment_label(score)
        emoji = {"Positive": "🟢", "Neutral": "🟡", "Negative": "🔴"}[label]
        st.markdown(f"**Sentiment:** {emoji} {label}  |  **Polarity Score:** `{score:+.3f}`")

    st.subheader("Recent Customer Feedback")
    st.dataframe(
        fdf[["order_date", "product", "customer_feedback", "sentiment_label", "sentiment_score"]]
        .sort_values("order_date", ascending=False)
        .head(15),
        use_container_width=True,
        hide_index=True,
    )

# ---- TAB 4: RAW DATA ----
with tab4:
    st.subheader("Filtered Dataset")
    st.dataframe(fdf, use_container_width=True, hide_index=True)
    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv, "filtered_kpi_data.csv", "text/csv")

st.markdown("---")
st.caption("Built with Streamlit, Plotly & TextBlob")
