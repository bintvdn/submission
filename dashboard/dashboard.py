import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

#Page Config
st.set_page_config(
    page_title="Air Quality Dashboard",
    page_icon="🌫️",
    layout="wide"
)

sns.set_theme(style="whitegrid")

#Load Data
@st.cache_data
def load_data():
    return pd.read_csv("dashboard/main_data.csv")


df = load_data()

#Helper (yang akan digunakan pada dashboard)
def categorize_air(score):
    if score < 220:
        return "Good"
    elif score < 250:
        return "Moderate"
    elif score < 270:
        return "Unhealthy"
    else:
        return "Very Unhealthy"


CATEGORY_ORDER = ["Good", "Moderate", "Unhealthy", "Very Unhealthy"]

CATEGORY_COLORS = {
    "Good": "#2E8B57",
    "Moderate": "#D4AC0D",
    "Unhealthy": "#E67E22",
    "Very Unhealthy": "#C0392B"
}

POLLUTANT_UNITS = {
    "PM2.5": "µg/m³",
    "PM10": "µg/m³",
    "SO2": "µg/m³",
    "NO2": "µg/m³",
    "CO": "µg/m³",
    "O3": "µg/m³"
}

#Sidebar Filter
st.sidebar.title("🌫️ Air Quality Filter")

years = sorted(df["year"].unique())
selected_years = st.sidebar.multiselect(
    "📅 Select Year",
    years,
    default=years
)

stations = ["All"] + sorted(df["station"].unique())
selected_station = st.sidebar.selectbox(
    "📍 Select Station",
    stations
)

#Data Filtering
filtered_df = df.copy()

if selected_years:
    filtered_df = filtered_df[filtered_df["year"].isin(selected_years)]

if selected_station != "All":
    filtered_df = filtered_df[filtered_df["station"] == selected_station]

#Data Processing
avg_score = filtered_df["pollution_score"].mean()

station_avg = (
    filtered_df.groupby("station")["pollution_score"]
    .mean()
    .sort_values()
)

best_station = station_avg.index[0] if not station_avg.empty else "-"
worst_station = station_avg.index[-1] if not station_avg.empty else "-"

trend_df = (
    filtered_df.groupby("year")["pollution_score"]
    .mean()
    .reset_index()
    .sort_values("year")
)

station_category = station_avg.reset_index()
station_category.columns = ["station", "score"]
station_category["category"] = station_category["score"].apply(categorize_air)

category_dist = (
    station_category["category"]
    .value_counts()
    .reindex(CATEGORY_ORDER, fill_value=0)
    .reset_index()
)
category_dist.columns = ["category", "count"]

year_summary = trend_df.copy()
year_summary.columns = ["Year", "Average Pollution Score"]

station_colors = [CATEGORY_COLORS[categorize_air(x)] for x in station_avg.values]

pollutant_cols = ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3"]
pollutant_avg = filtered_df[pollutant_cols].mean()

best_5 = station_avg.head(5).reset_index()
best_5.columns = ["station", "score"]

worst_5 = station_avg.sort_values(ascending=False).head(5).reset_index()
worst_5.columns = ["station", "score"]

#Dashboard Header
st.title("🌫️ Air Quality Dashboard")

st.markdown(
    """
    <div style="text-align: justify;">
    Dashboard ini menampilkan analisis kualitas udara berdasarkan pollution score,
    yaitu nilai rata-rata dari beberapa parameter polusi udara seperti PM2.5, PM10, SO2, NO2, CO, dan O3.
    Semakin tinggi nilai pollution score, maka semakin buruk kualitas udara pada suatu lokasi.
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("")

#Key Air Quality Metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("🌫️ Average Pollution Score", f"{avg_score:.2f}" if pd.notna(avg_score) else "-")

with col2:
    st.metric("✅ Best Air Quality Station", best_station)

with col3:
    st.metric("⚠️ Worst Air Quality Station", worst_station)

st.markdown("---")

#Yearly Pollution Trend
st.subheader("📈 Yearly Pollution Trend")

fig, ax = plt.subplots(figsize=(12, 5))
sns.lineplot(
    data=trend_df,
    x="year",
    y="pollution_score",
    marker="o",
    linewidth=3,
    color="#2E86AB",
    ax=ax
)

ax.set_xlabel("Year")
ax.set_ylabel("Average Pollution Score")
ax.set_xticks(sorted(trend_df["year"].unique()))
ax.set_xticklabels([str(y) for y in sorted(trend_df["year"].unique())])
ax.set_ylim(0, 350)

st.pyplot(fig)

st.markdown("---")

#Top 5 Best & Worst Stations
st.subheader("🏆 Top 5 Best & Worst Stations")

st.markdown(
    """
    <div style="text-align: justify;">
    Bagian ini menunjukkan lima stasiun dengan kualitas udara terbaik dan lima stasiun
    dengan kualitas udara terburuk berdasarkan rata-rata pollution score.
    </div>
    """,
    unsafe_allow_html=True
)

best_col, worst_col = st.columns(2)

with best_col:
    st.markdown("### 🟢 Best 5 Stations")
    for i, row in best_5.iterrows():
        st.success(f"{i+1}. **{row['station']}** — {row['score']:.2f}")

with worst_col:
    st.markdown("### 🔴 Worst 5 Stations")
    for i, row in worst_5.iterrows():
        st.error(f"{i+1}. **{row['station']}** — {row['score']:.2f}")

st.caption(
    "Nilai yang ditampilkan merupakan rata-rata pollution score pada masing-masing stasiun."
)

st.markdown("---")

#Station Comparison
st.subheader("🚉 Station Comparison")

fig, ax = plt.subplots(figsize=(12, 6))

sns.barplot(
    x=station_avg.values,
    y=station_avg.index,
    palette=station_colors,
    ax=ax
)

ax.set_xlabel("Average Pollution Score")
ax.set_ylabel("")

st.pyplot(fig)


st.markdown("---")

#Air Quality Category Distribution
st.subheader("📊 Air Quality Category Distribution")

fig, ax = plt.subplots(figsize=(10, 5))

sns.barplot(
    data=category_dist,
    x="category",
    y="count",
    order=CATEGORY_ORDER,
    palette=[CATEGORY_COLORS[c] for c in CATEGORY_ORDER],
    ax=ax
)

ax.set_xlabel("Category")
ax.set_ylabel("Number of Stations")
ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))

st.pyplot(fig)

st.markdown("---")

#Additional Pollution Information
st.subheader("💡 Additional Pollution Information")

st.markdown(
    """
    <div style="text-align: justify;">
    Bagian ini menampilkan rata-rata nilai masing-masing polutan sebagai informasi tambahan.
    Informasi berikut tidak digunakan untuk membandingkan tingkat bahaya antar polutan secara langsung,
    tetapi hanya untuk memberikan gambaran umum mengenai karakteristik data polusi udara yang diamati.
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

info_cols = st.columns(3)

for i, pollutant in enumerate(pollutant_cols):
    with info_cols[i % 3]:
        st.metric(
            label=f"{pollutant} Average Value",
            value=f"{pollutant_avg[pollutant]:.2f} {POLLUTANT_UNITS[pollutant]}"
        )

st.caption(
    "Catatan: Setiap polutan memiliki karakteristik, skala, dan konteks pengukuran yang berbeda. "
    "Oleh karena itu, nilai rata-rata ini ditampilkan sebagai informasi tambahan dan tidak digunakan "
    "sebagai dasar utama untuk membandingkan tingkat bahaya antar polutan."
)

st.markdown("---")

#Overall Summary
summary_col, grouping_col = st.columns([1, 2])

with summary_col:
    st.subheader("📌 Yearly Summary")
    st.dataframe(
        year_summary.style.format({"Average Pollution Score": "{:.2f}"}),
        use_container_width=True
    )

with grouping_col:
    st.subheader("📋 Station Grouping Result")
    st.dataframe(
        station_category.rename(columns={
            "station": "Station",
            "score": "Average Pollution Score",
            "category": "Category"
        }).style.format({"Average Pollution Score": "{:.2f}"}),
        use_container_width=True
    )

st.caption(
    "Kategori dibuat berdasarkan metode manual binning dari rata-rata pollution score setiap stasiun. "
    "Pendekatan ini digunakan untuk mempermudah interpretasi kondisi kualitas udara pada masing-masing stasiun."
)

st.markdown("---")

#Raw Data Preview
with st.expander("🔍 Show Raw Data"):
    st.dataframe(filtered_df.head(20), use_container_width=True)

#Dashboard Footer
st.caption("Air Quality Dashboard by Bintang Vandini")