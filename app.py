import json
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Car Market Analytics", page_icon="📊", layout="wide")


@st.cache_data
def load_dataframe(path="cars.json"):
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    rows = []
    for key, c in raw.items():
        rows.append(
            {
                "brand": c.get("brand", "Unknown"),
                "model": c.get("model", key.title()),
                "body_type": str(c.get("body_type", "Unknown")).title(),
                "fuel_type": str(c.get("fuel type", "Unknown")).title(),
                "price_lakhs": float(c.get("price_lakhs", 0)),
                "service_kms": int(c.get("service_kms", 10000)),
                "service_months": int(c.get("service_months", 12)),
                "pros_count": len(c.get("pros", [])),
                "cons_count": len(c.get("cons", [])),
                "best_for": ", ".join(t.title() for t in (c.get("built_for") or [])),
            }
        )
    df = pd.DataFrame(rows)
    df["tier"] = np.select(
        [
            df["price_lakhs"] < 20,
            df["price_lakhs"] < 45,
            df["price_lakhs"] < 140,
            df["price_lakhs"] < 350,
        ],
        ["Mass Market", "Premium", "Luxury", "Flagship"],
        default="Exotic / Ultra-Luxury",
    )
    return df


df = load_dataframe()
st.title("📊 Car Market Analytics (NumPy + Pandas)")
st.caption("Exploratory data analysis across Indian mass-market, luxury, and exotic cars.")

# --------------------
# SIDEBAR FILTERS
# --------------------
st.sidebar.header("Filter Dataset")

search_query = st.sidebar.text_input(
    "Search Brand or Model",
    placeholder="e.g. Ameo, Virtus, Slavia",
)

min_p, max_p = float(df["price_lakhs"].min()), float(df["price_lakhs"].max())
price_range = st.sidebar.slider(
    "Price Range (₹ Lakhs)",
    min_value=min_p,
    max_value=max_p,
    value=(min_p, max_p),
    step=1.0,
)

selected_tiers = st.sidebar.multiselect("Price Tier", sorted(df["tier"].unique()), default=[])
selected_fuels = st.sidebar.multiselect("Fuel Type", sorted(df["fuel_type"].unique()), default=[])
selected_bodies = st.sidebar.multiselect("Body Type", sorted(df["body_type"].unique()), default=[])

fdf = df.copy()
if search_query:
    fdf = fdf[
        fdf["brand"].str.contains(search_query, case=False, na=False)
        | fdf["model"].str.contains(search_query, case=False, na=False)
    ]

fdf = fdf[(fdf["price_lakhs"] >= price_range[0]) & (fdf["price_lakhs"] <= price_range[1])]

if selected_tiers:
    fdf = fdf[fdf["tier"].isin(selected_tiers)]
if selected_fuels:
    fdf = fdf[fdf["fuel_type"].isin(selected_fuels)]
if selected_bodies:
    fdf = fdf[fdf["body_type"].isin(selected_bodies)]

if fdf.empty:
    st.warning("No cars matched the selected filters!")
    st.stop()

st.caption(f"Showing **{fdf.shape[0]}** of **{df.shape[0]}** cars based on active filters.")

# Precompute NumPy Metrics
prices = fdf["price_lakhs"].to_numpy()
mean_p = np.mean(prices)
median_p = np.median(prices)
std_p = np.std(prices)
q1, q3 = np.percentile(prices, [25, 75])
iqr = q3 - q1

# ----------------------------
# TABBED DASHBOARD LAYOUT
# ----------------------------
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Chart Explorer", "⚖️ Compare Cars", "📋 Raw Data"])

# TAB 1: OVERVIEW
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Mean Price", f"₹{mean_p:.1f} L")
    c2.metric("Median Price", f"₹{median_p:.1f} L")
    c3.metric("Standard Deviation", f"₹{std_p:.1f} L")
    c4.metric("IQR (25th–75th)", f"₹{q1:.0f}–{q3:.0f} L")

    st.divider()
    st.subheader("Key Conclusions from the Data")

    most_exp = fdf.loc[fdf["price_lakhs"].idxmax()]
    least_exp = fdf.loc[fdf["price_lakhs"].idxmin()]

    brand_avg = fdf.groupby("brand")["price_lakhs"].mean().sort_values(ascending=False)
    top_brand = brand_avg.index[0]
    top_brand_val = brand_avg.iloc[0]

    fuel_counts = fdf["fuel_type"].value_counts()

    outlier_threshold = q3 + 1.5 * iqr
    outliers = fdf[fdf["price_lakhs"] > outlier_threshold]

    skew_msg = (
        "heavily **right-skewed** (luxury/exotic models pull the mean far above the median)"
        if mean_p > median_p * 1.3
        else "relatively **balanced** around the median"
    )

    st.markdown(f"""
    - **Market Skew:** With a mean of **₹{mean_p:.1f} L** vs. a median of **₹{median_p:.1f} L**, the filtered dataset is {skew_msg}.
    - **Price Extremes:** Most affordable is **{least_exp['brand']} {least_exp['model']}** (₹{least_exp['price_lakhs']:.1f} L), while the priciest is **{most_exp['brand']} {most_exp['model']}** (₹{most_exp['price_lakhs']:.1f} L).
    - **Highest-Priced Brand (avg):** **{top_brand}** leads with an average price of **₹{top_brand_val:.1f} L**.
    - **Outliers (IQR Method):** Using `Q3 + 1.5 × IQR` (threshold: **₹{outlier_threshold:.1f} L**), **{len(outliers)}** model(s) qualify as statistical price outliers.
    - **Most Common Fuel Type:** **{fuel_counts.index[0]}** dominates this selection with **{fuel_counts.iloc[0]}** model(s) ({fuel_counts.iloc[0] / len(fdf) * 100:.1f}%).
    """)

    if not outliers.empty:
        with st.expander("View Statistical Price Outliers"):
            st.dataframe(
                outliers[["brand", "model", "fuel_type", "price_lakhs", "tier"]].sort_values("price_lakhs", ascending=False),
                use_container_width=True,
                hide_index=True,
            )

# TAB 2: INTERACTIVE CHART EXPLORER
with tab2:
    st.subheader("Interactive Chart Explorer")
    cc1, cc2, cc3 = st.columns(3)
    group_col = cc1.selectbox("Group By", ["brand", "body_type", "fuel_type", "tier"])
    metric_col = cc2.selectbox(
        "Metric",
        ["price_lakhs", "service_kms", "service_months", "pros_count", "cons_count"],
    )
    agg_func = cc3.selectbox("Calculation", ["mean", "median", "max", "min", "count"])

    if agg_func == "count":
        chart_data = fdf.groupby(group_col)[metric_col].count().sort_values(ascending=False)
    else:
        chart_data = fdf.groupby(group_col)[metric_col].agg(agg_func).sort_values(ascending=False).round(1)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.caption(f"{agg_func.title()} of `{metric_col}` by `{group_col}`")
        st.bar_chart(chart_data)
    with col2:
        st.caption("Cars by Fuel Type")
        st.bar_chart(fdf["fuel_type"].value_counts())

# TAB 3: SIDE-BY-SIDE CAR COMPARATOR
with tab3:
    st.subheader("Compare Cars Side-by-Side")
    comp_source = fdf.copy()
    comp_source["full_name"] = comp_source["brand"] + " " + comp_source["model"]

    picked_cars = st.multiselect(
        "Select 2 or 3 cars to compare",
        options=sorted(comp_source["full_name"].unique()),
        max_selections=3,
    )

    if len(picked_cars) >= 2:
        comp_df = comp_source[comp_source["full_name"].isin(picked_cars)].set_index("full_name")
        cols_to_show = [
            "price_lakhs",
            "fuel_type",
            "body_type",
            "service_kms",
            "service_months",
            "tier",
            "pros_count",
            "cons_count",
            "best_for",
        ]
        st.dataframe(comp_df[cols_to_show].T, use_container_width=True)
    elif len(picked_cars) == 1:
        st.info("Pick at least one more car to see the side-by-side comparison.")

# TAB 4: RAW DATA & EXPORT
with tab4:
    st.subheader("Filtered Dataset")
    st.dataframe(fdf, use_container_width=True, hide_index=True)

    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Filtered CSV", data=csv, file_name="car_analytics.csv", mime="text/csv")