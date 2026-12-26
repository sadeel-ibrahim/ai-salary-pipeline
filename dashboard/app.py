from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st
import plotly.express as px
import pycountry

st.set_page_config(
    page_title="AI Salary & Economic Analytics",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background: radial-gradient(ellipse at top right,#19365b 0%,#0b1729 48%,#080f1e 100%); color:#e5eefc;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stSidebar"] {background:#101e33; border-right:1px solid #263d59;}
.block-container {padding-top:2rem;padding-bottom:2rem;}
[data-testid="stMetric"] {background:linear-gradient(135deg,#172d49,#101d32);border:1px solid #304b6c;padding:20px;border-radius:16px;box-shadow:0 8px 24px #0003;transition:transform .2s,border-color .2s;animation:appear .5s ease-out;}
[data-testid="stMetric"]:hover {transform:translateY(-4px);border-color:#38bdf8;}
[data-testid="stMetricValue"] {font-size:clamp(20px,3vw,30px);color:#67e8f9;}
[data-testid="stMetricLabel"], h1,h2,h3,p,label {color:#e5eefc;}
[data-testid="stCaptionContainer"] p {color:#a9bfd9;}
[data-testid="stPlotlyChart"] {background:#101e33;border:1px solid #263d59;border-radius:16px;padding:8px;}
[data-baseweb="tab-list"] {gap:8px;flex-wrap:wrap;}
[data-baseweb="tab"] {color:#dbeafe;}
[data-testid="stSidebar"] [data-baseweb="select"] > div {background:#172b46;color:#e5eefc;}
.stButton button,.stDownloadButton button {background:#193653;color:#e5eefc;border:1px solid #385a7c;border-radius:10px;}
@keyframes appear {from {opacity:0;transform:translateY(8px);} to {opacity:1;transform:translateY(0);}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;}}
</style>
""", unsafe_allow_html=True)

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "curated" / "salary_analytics.duckdb"

BLUE = "#38BDF8"
TEAL = "#2DD4BF"
COLORS = ["#38BDF8", "#2DD4BF", "#F59E0B", "#A78BFA"]


@st.cache_data
def load_data(db_version):
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute(
            "SELECT * FROM fact_salary_econ"
        ).df()


def country_name(code):
    country = pycountry.countries.get(alpha_3=str(code))
    return country.name if country else str(code)


def show_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#101e33",
        colorway=COLORS,
        margin=dict(l=20, r=20, t=55, b=20),
        legend_title_text="",
        font=dict(size=13, color="#dbeafe")
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)


def money(value):
    return f"${value:,.0f}" if pd.notna(value) else "N/A"


if not DB_PATH.exists():
    st.error("Database not found. Run the pipeline first.")
    st.stop()

df = load_data(DB_PATH.stat().st_mtime_ns)

df["Country"] = df["iso3_code"].apply(country_name)

df["Experience"] = df["experience_level"].map({
    "EN": "Entry-Level",
    "MI": "Mid-Level",
    "SE": "Senior-Level",
    "EX": "Executive"
}).fillna(df["experience_level"])

df["Employment"] = df["employment_type"].map({
    "FT": "Full-Time",
    "PT": "Part-Time",
    "CT": "Contract",
    "FL": "Freelance"
}).fillna(df["employment_type"])

all_years = sorted(df["year"].dropna().unique())


def reset_filters():
    st.session_state["years"] = all_years
    st.session_state["countries"] = []
    st.session_state["experience"] = []
    st.session_state["jobs"] = []


st.sidebar.title("Dashboard Filters")

st.sidebar.button(
    "Reset Filters",
    on_click=reset_filters,
    use_container_width=True
)

years = st.sidebar.multiselect(
    "Work Year",
    all_years,
    default=all_years,
    key="years"
)

countries = st.sidebar.multiselect(
    "Country",
    sorted(df["Country"].unique()),
    key="countries"
)

experience = st.sidebar.multiselect(
    "Experience Level",
    sorted(df["Experience"].dropna().unique()),
    key="experience"
)

jobs = st.sidebar.multiselect(
    "Job Title",
    sorted(df["job_title"].dropna().unique()),
    key="jobs"
)

st.sidebar.divider()
st.sidebar.caption("AI Salary & Economic Pipeline")
st.sidebar.caption("Local execution | DuckDB + Streamlit")

filtered = df[df["year"].isin(years)].copy()

if countries:
    filtered = filtered[filtered["Country"].isin(countries)]

if experience:
    filtered = filtered[filtered["Experience"].isin(experience)]

if jobs:
    filtered = filtered[filtered["job_title"].isin(jobs)]

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

complete = filtered[
    filtered["Real_Purchasing_Power"].notna()
].copy()

coverage = len(complete) / len(filtered) * 100

st.title("AI Salary & Economic Analytics")

st.caption(
    "Global AI salaries, inflation, cost of living "
    "and estimated purchasing power | 2020–2023"
)

a, b = st.columns(2)

a.metric("Salary Records", f"{len(filtered):,}")
b.metric("Average Salary (USD)", money(filtered["salary_usd"].mean()))

c, d = st.columns(2)

c.metric(
    "Average Real Purchasing Power",
    money(complete["Real_Purchasing_Power"].mean())
)

d.metric("Economic Data Coverage", f"{coverage:.2f}%")

st.divider()

overview, country, economics, quality, explorer, architecture = st.tabs([
    "Overview",
    "Country Analysis",
    "Economic Analysis",
    "Data Quality",
    "Data Explorer",
    "Pipeline Architecture"
])

# ==========================================
# TAB 1: OVERVIEW
# ==========================================

with overview:

    st.subheader("Smart Insights")
    st.caption("Calculated from the current filters; descriptive, not causal.")
    dominant = filtered["Country"].value_counts()
    st.info(f"{dominant.index[0]} accounts for {dominant.iloc[0] / len(filtered):.1%} of selected salary records. Economic coverage is {coverage:.2f}%.")
    if not complete.empty:
        delta = complete["Real_Purchasing_Power"].mean() - complete["salary_usd"].mean()
        st.write(f"On the same complete records, estimated purchasing power differs from nominal salary by {delta:+,.0f} USD on average.")
    st.subheader("Salary Trends")

    yearly = filtered.groupby("year", as_index=False).agg(
        average_salary=("salary_usd", "mean"),
        records=("salary_usd", "size")
    )

    fig = px.line(
        yearly,
        x="year",
        y="average_salary",
        markers=True,
        hover_data=["records"],
        title="Average AI Salary by Work Year",
        labels={
            "year": "Work Year",
            "average_salary": "Average Salary (USD)",
            "records": "Salary Records"
        },
        color_discrete_sequence=[BLUE]
    )

    fig.update_xaxes(dtick=1)
    fig.update_yaxes(tickprefix="$")
    show_chart(fig)

    left, right = st.columns(2)

    with left:

        exp = filtered.groupby(
            "Experience", as_index=False
        )["salary_usd"].mean()

        fig = px.bar(
            exp,
            x="Experience",
            y="salary_usd",
            title="Salary by Experience Level",
            labels={"salary_usd": "Average Salary (USD)"},
            color="Experience",
            color_discrete_sequence=COLORS,
            category_orders={
                "Experience": [
                    "Entry-Level",
                    "Mid-Level",
                    "Senior-Level",
                    "Executive"
                ]
            }
        )

        fig.update_layout(showlegend=False)
        show_chart(fig)

    with right:

        employment = filtered["Employment"].value_counts().reset_index()
        employment.columns = ["Employment", "Records"]

        fig = px.pie(
            employment,
            names="Employment",
            values="Records",
            hole=0.5,
            title="Employment Distribution",
            color_discrete_sequence=COLORS
        )

        show_chart(fig)

    top_jobs = filtered.groupby(
        "job_title", as_index=False
    ).agg(
        average_salary=("salary_usd", "mean"),
        records=("salary_usd", "size")
    )

    top_jobs = top_jobs[
        top_jobs["records"] >= 5
    ].nlargest(10, "average_salary")

    if top_jobs.empty:
        st.info("No job titles have at least five records.")
    else:
        fig = px.bar(
            top_jobs.sort_values("average_salary"),
            x="average_salary",
            y="job_title",
            orientation="h",
            title="Top 10 Average Salaries by Job Title",
            hover_data=["records"],
            labels={
                "average_salary": "Average Salary (USD)",
                "job_title": "Job Title"
            },
            color_discrete_sequence=[BLUE]
        )

        show_chart(fig)

# ==========================================
# TAB 2: COUNTRY ANALYSIS
# ==========================================

with country:

    st.subheader("Global Salary Distribution")

    st.caption(
        "Country rankings include only countries "
        "with at least five salary records."
    )

    country_stats = filtered.groupby(
        ["iso3_code", "Country"], as_index=False
    ).agg(
        average_salary=("salary_usd", "mean"),
        records=("salary_usd", "size")
    )

    country_stats = country_stats[
        country_stats["records"] >= 5
    ]

    if country_stats.empty:
        st.info("No countries meet the minimum sample size.")

    else:

        fig = px.choropleth(
            country_stats,
            locations="iso3_code",
            locationmode="ISO-3",
            color="average_salary",
            hover_name="Country",
            hover_data=["records"],
            color_continuous_scale="Teal",
            title="Average AI Salary Across Countries",
            labels={
                "average_salary": "Salary (USD)",
                "records": "Records"
            }
        )

        fig.update_geos(bgcolor="#101e33", landcolor="#263d59", oceancolor="#101e33", showocean=True, showcountries=True, countrycolor="#64748b")
        show_chart(fig)

        top_countries = country_stats.nlargest(
            15, "average_salary"
        ).sort_values("average_salary")

        fig = px.bar(
            top_countries,
            x="average_salary",
            y="Country",
            orientation="h",
            title="Top 15 Countries by Average Salary",
            hover_data=["records"],
            labels={
                "average_salary": "Average Salary (USD)"
            },
            color_discrete_sequence=[BLUE]
        )

        show_chart(fig)

    st.subheader("Salary Record Distribution")

    distribution = filtered["Country"].value_counts().head(10).reset_index()
    distribution.columns = ["Country", "Records"]

    fig = px.bar(
        distribution,
        x="Country",
        y="Records",
        title="Countries with the Most Salary Records",
        color_discrete_sequence=[TEAL]
    )

    show_chart(fig)

    st.caption(
        "The dataset is geographically skewed. "
        "Record counts should be considered when comparing countries."
    )

# ==========================================
# TAB 3: ECONOMIC ANALYSIS
# ==========================================

with economics:

    st.subheader("Salary and Purchasing Power")

    st.caption(
        "Purchasing power uses complete economic records only. "
        "Cost of living is based on the 2024 reference snapshot."
    )

    if complete.empty:
        st.warning("No complete economic records for these filters.")

    else:

        power = complete.groupby(
            "Country", as_index=False
        ).agg(
            nominal_salary=("salary_usd", "mean"),
            real_power=("Real_Purchasing_Power", "mean"),
            gap=("Purchasing_Power_Gap_Pct", "mean"),
            records=("salary_usd", "size")
        )

        power = power[power["records"] >= 5]

        if power.empty:
            st.info(
                "Country comparisons require at least "
                "five complete records."
            )

        else:

            top_power = power.nlargest(15, "real_power")

            comparison = top_power.rename(columns={
                "nominal_salary": "Nominal Salary",
                "real_power": "Real Purchasing Power"
            })

            fig = px.bar(
                comparison,
                x="Country",
                y=["Nominal Salary", "Real Purchasing Power"],
                barmode="group",
                title="Nominal Salary vs Real Purchasing Power",
                labels={"value": "Estimated Amount (USD)"},
                color_discrete_sequence=[BLUE, TEAL]
            )

            show_chart(fig)

            fig = px.bar(
                top_power.sort_values("gap"),
                x="gap",
                y="Country",
                orientation="h",
                title="Average Purchasing Power Gap (%)",
                labels={"gap": "Average Gap (%)"},
                color="gap",
                color_continuous_scale="RdBu_r",
                color_continuous_midpoint=0
            )

            show_chart(fig)

            st.caption(
                "Negative gap: estimated purchasing power exceeds "
                "nominal salary. Positive gap: it is lower."
            )

        fig = px.scatter(
            complete,
            x="cost_of_living_idx",
            y="salary_usd",
            color="Experience",
            hover_data=["Country", "job_title"],
            title="Cost of Living vs Nominal Salary",
            labels={
                "cost_of_living_idx": "Cost of Living Index",
                "salary_usd": "Salary (USD)"
            },
            color_discrete_sequence=COLORS
        )

        show_chart(fig)

    st.subheader("Inflation Analysis")

    inflation = filtered[
        ["Country", "year", "inflation_rate"]
    ].dropna().drop_duplicates()

    if inflation.empty:
        st.info("No inflation data for these filters.")

    else:

        selected_countries = (
            filtered["Country"].value_counts().head(5).index
        )

        inflation = inflation[
            inflation["Country"].isin(selected_countries)
        ].sort_values("year")

        fig = px.line(
            inflation,
            x="year",
            y="inflation_rate",
            color="Country",
            markers=True,
            title="Annual Inflation in Selected Countries",
            labels={
                "year": "Work Year",
                "inflation_rate": "Inflation Rate (%)"
            }
        )

        fig.update_xaxes(dtick=1)
        show_chart(fig)

        st.caption(
            "Shows available annual World Bank inflation values "
            "for up to five countries with the most salary records."
        )

# ==========================================
# TAB 4: DATA QUALITY
# ==========================================

with quality:

    st.subheader("Economic Integration Quality")

    q1, q2 = st.columns(2)

    q1.metric("Complete Records", f"{len(complete):,}")
    q2.metric(
        "Incomplete Records",
        f"{len(filtered) - len(complete):,}"
    )

    gauge = px.pie(names=["Complete", "Incomplete"], values=[len(complete), len(filtered)-len(complete)], hole=0.78, color_discrete_sequence=[TEAL, "#F59E0B"], title="Economic Coverage")
    gauge.update_traces(textinfo="none", sort=False)
    gauge.add_annotation(text=f"{coverage:.2f}%", x=0.5, y=0.5, showarrow=False, font=dict(size=26, color="#67e8f9"))
    show_chart(gauge)

    status = filtered[
        "integration_status"
    ].value_counts().reset_index()

    status.columns = ["Status", "Records"]

    fig = px.bar(
        status,
        x="Status",
        y="Records",
        color="Status",
        text="Records",
        title="Economic Integration Status",
        color_discrete_map={
            "COMPLETE": "#2DD4BF",
            "MISSING_COL": "#F59E0B",
            "MISSING_INFLATION": "#F97316",
            "MISSING_BOTH": "#DC2626"
        }
    )

    show_chart(fig)

    missing = pd.DataFrame({
        "Field": [
            "Cost of Living",
            "Inflation",
            "Real Purchasing Power"
        ],
        "Missing Records": [
            filtered["cost_of_living_idx"].isna().sum(),
            filtered["inflation_rate"].isna().sum(),
            filtered["Real_Purchasing_Power"].isna().sum()
        ]
    })

    st.dataframe(
        missing,
        hide_index=True,
        use_container_width=True
    )

    st.info(
        "Missing economic values are preserved as NULL. "
        "No synthetic values are used to fill missing records."
    )

    st.caption(
        "This section measures integration completeness, "
        "not all upstream data quality rules."
    )

# ==========================================
# TAB 5: DATA EXPLORER
# ==========================================

with explorer:

    st.subheader("Explore Salary and Economic Data")

    display_columns = [
        "year",
        "Country",
        "job_title",
        "Experience",
        "Employment",
        "salary_usd",
        "cost_of_living_idx",
        "inflation_rate",
        "COL_Adjusted_Salary",
        "Real_Purchasing_Power",
        "Purchasing_Power_Gap_Pct",
        "integration_status"
    ]

    st.dataframe(
        filtered[display_columns],
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        label="Download Filtered Data (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_salary_analytics.csv",
        mime="text/csv"
    )

with architecture:
    st.subheader("From Raw Data to Analytics")
    st.caption("Logical architecture | local Python and DuckDB execution")
    st.graphviz_chart('''digraph {
      graph [bgcolor="#101e33", rankdir=TB, pad=0.3];
      node [shape=box, style="rounded,filled", fillcolor="#193653", color="#38bdf8", fontcolor="white", fontname="Arial"];
      edge [color="#67e8f9"];
      sources [label="Sources: Salaries / World Bank / Cost of Living"];
      raw [label="Raw ingestion | Job 1"];
      clean [label="Cleaning and ISO-3 mapping | Job 2"];
      quarantine [label="Quarantine and quality reports", color="#F59E0B"];
      curated [label="Integration | Job 3"];
      warehouse [label="DuckDB Star Schema: Fact + Country + Year"];
      dashboard [label="Streamlit + Plotly Analytics", color="#2DD4BF"];
      sources -> raw -> clean -> curated -> warehouse -> dashboard;
      clean -> quarantine;
    }''')
    st.caption("Architecture is a logical overview, not a live execution monitor.")
    st.write("Curated database: `salary_analytics.duckdb`")
    st.write("Fact table: `fact_salary_econ` | Dimensions: `dim_country`, `dim_year`")

st.divider()

with st.expander("Methodology & Limitations"):

    st.markdown("""
    **Data Sources**

    - AI salary dataset.
    - Cost of Living Index 2024.
    - Global inflation dataset.
    - World Bank Inflation API.

    **Methodology**

    - Country standardization using ISO-3 codes.
    - Data cleaning and quarantine.
    - Country and year-based economic integration.
    - Star schema stored in DuckDB.
    - Interactive visualization using Streamlit and Plotly.

    **Limitations**

    - Salary records cover 2020–2023.
    - Cost of living is a fixed 2024 reference snapshot.
    - Inflation is matched by country and work year.
    - Missing economic values remain NULL.
    - Country rankings require at least five records.
    - Salary records are geographically skewed toward the US.
    - Purchasing power is an analytical estimate,
      not a standardized PPP conversion.
    - Annual inflation adjustment does not represent
      cumulative inflation to a common base year.
    """)

    st.latex(
        r"COLAdjustedSalary = "
        r"\frac{SalaryUSD}{COLIndex/100}"
    )

    st.latex(
        r"RealPurchasingPower = "
        r"\frac{COLAdjustedSalary}{1+InflationRate/100}"
    )

    st.latex(
        r"GapUSD = SalaryUSD - RealPurchasingPower"
    )

    st.latex(
        r"GapPct = \frac{GapUSD}{SalaryUSD}\times100"
    )

st.caption(
    "AI Salary & Economic Pipeline | "
    "Data Engineering Project | Manar & Sadeel"
)
