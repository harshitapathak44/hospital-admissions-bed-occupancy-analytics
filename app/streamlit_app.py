import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="MedPulse Analytics | Hospital Admissions & Bed Occupancy",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Executive Healthcare CSS
st.markdown(
    """
    <style>
    /* Main background & typography */
    .stApp {
        background-color: #F8FAFC;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1380px;
    }

    /* Executive Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #0F172A 0%, #115E59 55%, #0F766E 100%);
        padding: 1.5rem 2rem;
        border-radius: 14px;
        color: #FFFFFF;
        margin-bottom: 1.25rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.15);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        color: #CCFBF1;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.5rem;
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.25;
        color: #FFFFFF;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        color: #E2E8F0;
        margin-top: 0.4rem;
        margin-bottom: 0;
    }

    /* KPI Cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #0F766E;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.08);
    }
    div[data-testid="stMetricLabel"] > div {
        font-size: 0.82rem;
        font-weight: 600;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetricValue"] > div {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0F172A;
    }

    /* Section Card Containers */
    .section-header {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.15rem;
    }
    .section-caption {
        font-size: 0.82rem;
        color: #64748B;
        margin-bottom: 0.75rem;
    }

    /* Sidebar Polish */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #FFFFFF;
        padding: 0.35rem;
        border-radius: 10px;
        border: 1px solid #E2E8F0;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.45rem 1rem;
        font-weight: 600;
        color: #475569;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0F766E !important;
        color: #FFFFFF !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data/processed/hospital_admissions_clean.csv"
OCC_PATH = ROOT / "data/processed/daily_bed_occupancy.csv"
QUALITY_PATH = ROOT / "reports/data_quality_report.csv"

CAPACITY = {
    "Cardiology": 32,
    "Neurology": 26,
    "Orthopedics": 40,
    "General Medicine": 55,
    "Pediatrics": 28,
    "Oncology": 24,
}


@st.cache_data
def load_data():
    if not CLEAN_PATH.exists() or not OCC_PATH.exists():
        return None, None, None
    adm = pd.read_csv(CLEAN_PATH, parse_dates=["admission_date", "discharge_date"])
    occ = pd.read_csv(OCC_PATH, parse_dates=["census_date"])
    dq = pd.read_csv(QUALITY_PATH) if QUALITY_PATH.exists() else pd.DataFrame()
    return adm, occ, dq


adm_df, occ_df, dq_df = load_data()

if adm_df is None or occ_df is None:
    st.error(
        "Processed datasets not found. Run `python src/clean_data.py` and `python src/analyze.py` first."
    )
    st.stop()

# Sidebar Filter Controls
with st.sidebar:
    st.markdown("### 🏥 MedPulse Controls")
    st.caption("Slice hospital operations across departments, timelines, and intake channels.")
    st.markdown("---")

    all_depts = sorted(adm_df["department"].dropna().unique().tolist())
    selected_depts = st.multiselect(
        "Clinical Department",
        options=all_depts,
        default=all_depts,
    )

    all_years = sorted(adm_df["admission_year"].dropna().unique().tolist())
    selected_years = st.multiselect(
        "Calendar Year",
        options=all_years,
        default=all_years,
    )

    # Month slicer dependent on selected years
    available_months = sorted(
        adm_df[adm_df["admission_year"].isin(selected_years if selected_years else all_years)][
            "admission_month"
        ]
        .dropna()
        .unique()
        .tolist()
    )
    selected_months = st.multiselect(
        "Admission Month (Optional)",
        options=available_months,
        default=[],
        placeholder="All months in selected year(s)",
    )

    all_types = sorted(adm_df["admission_type"].dropna().unique().tolist())
    selected_types = st.multiselect(
        "Admission Channel",
        options=all_types,
        default=all_types,
    )

    st.markdown("---")
    st.info(
        "**Capacity Baseline:** 205 configured beds across 6 wards (Midnight Census rule, discharge date exclusive)."
    )
    st.caption("Dataset: Synthetic academic healthcare records (600 validated encounters).")

# Executive Hero Header
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-badge">Healthcare Operations & Capacity Intelligence</div>
        <h1 class="hero-title">Hospital Admissions & Bed Occupancy Dashboard</h1>
        <p class="hero-subtitle">
            Real-time clinical throughput, completed length-of-stay (LOS) benchmarks, and midnight-census ward utilization.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not selected_depts or not selected_years or not selected_types:
    st.warning("Please select at least one Department, Year, and Admission Channel in the sidebar.")
    st.stop()

# Filter admissions
month_filter = selected_months if selected_months else available_months
filtered_adm = adm_df[
    (adm_df["department"].isin(selected_depts))
    & (adm_df["admission_year"].isin(selected_years))
    & (adm_df["admission_month"].isin(month_filter))
    & (adm_df["admission_type"].isin(selected_types))
].copy()

if filtered_adm.empty:
    st.warning("No admission records match the current filter selection. Try broadening your filters.")
    st.stop()

# Date bounds for occupancy
if selected_months:
    min_c_date = pd.Timestamp(f"{min(selected_months)}-01")
    max_month_dt = pd.Timestamp(f"{max(selected_months)}-01") + pd.offsets.MonthEnd(1)
    max_c_date = min(max_month_dt, occ_df["census_date"].max())
else:
    min_c_date = pd.Timestamp(f"{min(selected_years)}-01-01")
    max_c_date = min(pd.Timestamp(f"{max(selected_years)}-12-31"), occ_df["census_date"].max())

min_c_date = max(min_c_date, occ_df["census_date"].min())

if len(selected_types) == len(all_types):
    filtered_occ = occ_df[
        (occ_df["department"].isin(selected_depts))
        & (occ_df["census_date"] >= min_c_date)
        & (occ_df["census_date"] <= max_c_date)
    ].copy()
else:
    rows = []
    for day in pd.date_range(min_c_date, max_c_date, freq="D"):
        for dept in selected_depts:
            cap = CAPACITY[dept]
            active = filtered_adm[
                (filtered_adm["department"] == dept)
                & (filtered_adm["admission_date"] <= day)
                & (filtered_adm["discharge_date"].isna() | (filtered_adm["discharge_date"] > day))
            ]
            occ_count = int(active["admission_id"].nunique())
            rows.append(
                {
                    "census_date": day,
                    "department": dept,
                    "bed_capacity": cap,
                    "occupied_beds": occ_count,
                    "available_beds": max(cap - occ_count, 0),
                    "occupancy_pct": round(100.0 * occ_count / cap, 2),
                }
            )
    filtered_occ = pd.DataFrame(rows)

# KPI Calculations
total_admissions = int(filtered_adm["admission_id"].nunique())
currently_admitted = int(filtered_adm["discharge_date"].isna().sum())
same_day_count = int(filtered_adm["is_same_day_discharge"].sum())
completed_stays = filtered_adm[filtered_adm["discharge_date"].notna()]
avg_los = float(completed_stays["length_of_stay_days"].mean()) if not completed_stays.empty else 0.0

daily_agg = (
    filtered_occ.groupby("census_date", as_index=False)
    .agg(occupied_beds=("occupied_beds", "sum"), bed_capacity=("bed_capacity", "sum"))
)
daily_agg["occupancy_pct"] = (100.0 * daily_agg["occupied_beds"] / daily_agg["bed_capacity"]).round(2)

avg_occ_pct = float(daily_agg["occupancy_pct"].mean()) if not daily_agg.empty else 0.0
peak_row = daily_agg.sort_values(["occupancy_pct", "census_date"], ascending=[False, True]).iloc[0]
peak_occ_pct = float(peak_row["occupancy_pct"])
peak_occ_date = peak_row["census_date"].strftime("%d %b %Y")

# KPI Cards Row
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Admissions", f"{total_admissions:,}", delta=f"{same_day_count} same-day", delta_color="off")
k2.metric("Currently Admitted", f"{currently_admitted:,}", delta="Active open stays", delta_color="off")
k3.metric("Avg Completed LOS", f"{avg_los:.2f} days", delta="Excludes open stays", delta_color="off")
k4.metric("Avg Bed Occupancy", f"{avg_occ_pct:.2f}%", delta="Midnight census", delta_color="off")
k5.metric("Peak Occupancy", f"{peak_occ_pct:.2f}%", delta=f"Peak: {peak_occ_date}", delta_color="off")

st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

# Common Plotly Theme Helper
PLOTLY_LAYOUT = dict(
    font=dict(family="Inter, sans-serif", size=12, color="#1E293B"),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#FFFFFF",
    hovermode="x unified",
    margin=dict(t=24, b=24, l=12, r=12),
)

# Row 1: Department Throughput & Monthly Intake Trend
col_left, col_right = st.columns(2, gap="large")

with col_left:
    with st.container(border=True):
        st.markdown('<div class="section-header">Admissions & Average LOS by Department</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Bar height shows total volume; color intensity reflects mean length of stay.</div>', unsafe_allow_html=True)
        dept_chart_df = (
            filtered_adm.groupby("department", as_index=False)
            .agg(
                admissions=("admission_id", "count"),
                avg_los=("length_of_stay_days", "mean"),
            )
            .sort_values("admissions", ascending=False)
        )
        dept_chart_df["avg_los"] = dept_chart_df["avg_los"].round(2)
        fig_dept = px.bar(
            dept_chart_df,
            x="department",
            y="admissions",
            color="avg_los",
            text="admissions",
            color_continuous_scale=["#99F6E4", "#0D9488", "#115E59"],
            labels={
                "department": "Department",
                "admissions": "Total Admissions",
                "avg_los": "Avg LOS (Days)",
            },
        )
        fig_dept.update_traces(textposition="outside", marker_line_width=0)
        fig_dept.update_layout(
            **PLOTLY_LAYOUT,
            height=360,
            xaxis=dict(showgrid=False, title=""),
            yaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="Admissions"),
            coloraxis_colorbar=dict(title="Avg LOS", thickness=12),
        )
        st.plotly_chart(fig_dept, width="stretch")

with col_right:
    with st.container(border=True):
        st.markdown('<div class="section-header">Monthly Admission Trend by Channel</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Patient intake trajectory segmented across Emergency, Elective, and Referral pathways.</div>', unsafe_allow_html=True)
        monthly_df = (
            filtered_adm.groupby(["admission_month", "admission_type"], as_index=False)
            .agg(admissions=("admission_id", "count"))
            .sort_values("admission_month")
        )
        fig_month = px.line(
            monthly_df,
            x="admission_month",
            y="admissions",
            color="admission_type",
            markers=True,
            color_discrete_map={
                "Emergency": "#DC2626",
                "Elective": "#0F766E",
                "Referral": "#2563EB",
            },
            labels={
                "admission_month": "Month",
                "admissions": "Admissions",
                "admission_type": "Channel",
            },
        )
        fig_month.update_traces(line=dict(width=2.5), marker=dict(size=6))
        fig_month.update_layout(
            **PLOTLY_LAYOUT,
            height=360,
            xaxis=dict(showgrid=False, title=""),
            yaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="Admissions"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=""),
        )
        st.plotly_chart(fig_month, width="stretch")

# Row 2: Daily Bed Utilization & Ward Occupancy Comparison
col_occ1, col_occ2 = st.columns(2, gap="large")

with col_occ1:
    with st.container(border=True):
        st.markdown('<div class="section-header">Daily Midnight-Census Bed Utilization</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Occupied beds plotted against configured ward capacity threshold.</div>', unsafe_allow_html=True)
        fig_occ_trend = go.Figure()
        fig_occ_trend.add_trace(
            go.Scatter(
                x=daily_agg["census_date"],
                y=daily_agg["occupied_beds"],
                mode="lines",
                name="Occupied Beds",
                fill="tozeroy",
                fillcolor="rgba(15, 118, 110, 0.12)",
                line=dict(color="#0F766E", width=2.2),
            )
        )
        fig_occ_trend.add_trace(
            go.Scatter(
                x=daily_agg["census_date"],
                y=daily_agg["bed_capacity"],
                mode="lines",
                name="Configured Capacity",
                line=dict(color="#E11D48", width=1.8, dash="dash"),
            )
        )
        fig_occ_trend.update_layout(
            **PLOTLY_LAYOUT,
            height=360,
            xaxis=dict(showgrid=False, title=""),
            yaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="Beds"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_occ_trend, width="stretch")

with col_occ2:
    with st.container(border=True):
        st.markdown('<div class="section-header">Average vs. Peak Occupancy % by Department</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Identifies clinical units experiencing high surge stress relative to baseline load.</div>', unsafe_allow_html=True)
        dept_occ_summary = (
            filtered_occ.groupby("department", as_index=False)
            .agg(
                avg_occupancy_pct=("occupancy_pct", "mean"),
                peak_occupancy_pct=("occupancy_pct", "max"),
            )
            .sort_values("peak_occupancy_pct", ascending=False)
        )
        dept_occ_summary["avg_occupancy_pct"] = dept_occ_summary["avg_occupancy_pct"].round(2)
        dept_occ_summary["peak_occupancy_pct"] = dept_occ_summary["peak_occupancy_pct"].round(2)

        dept_occ_melted = dept_occ_summary.melt(
            id_vars="department",
            value_vars=["avg_occupancy_pct", "peak_occupancy_pct"],
            var_name="Metric",
            value_name="Occupancy %",
        )
        dept_occ_melted["Metric"] = dept_occ_melted["Metric"].replace(
            {"avg_occupancy_pct": "Average Occupancy %", "peak_occupancy_pct": "Peak Occupancy %"}
        )
        fig_occ_bar = px.bar(
            dept_occ_melted,
            x="department",
            y="Occupancy %",
            color="Metric",
            barmode="group",
            text="Occupancy %",
            color_discrete_sequence=["#0284C7", "#F59E0B"],
        )
        fig_occ_bar.update_traces(textposition="outside", marker_line_width=0)
        fig_occ_bar.update_layout(
            **PLOTLY_LAYOUT,
            height=360,
            xaxis=dict(showgrid=False, title=""),
            yaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="Occupancy %"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=""),
        )
        st.plotly_chart(fig_occ_bar, width="stretch")

st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

# Operational Drill-Down Tabs
tab1, tab2, tab3 = st.tabs(
    ["📋 Patient Encounter Drill-Down", "🔥 Top 10 Peak-Load Days", "🛡️ Data Quality & Audit Log"]
)

with tab1:
    display_cols = [
        "admission_id",
        "patient_id",
        "department",
        "ward",
        "admission_date",
        "discharge_date",
        "admission_type",
        "gender",
        "age",
        "status",
        "length_of_stay_days",
    ]
    st.dataframe(filtered_adm[display_cols], width="stretch", height=340)
    csv_bytes = filtered_adm[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Export Filtered Encounters (CSV)",
        data=csv_bytes,
        file_name="filtered_hospital_admissions.csv",
        mime="text/csv",
    )

with tab2:
    top_peaks = daily_agg.sort_values(["occupancy_pct", "census_date"], ascending=[False, True]).head(10).copy()
    top_peaks["census_date"] = top_peaks["census_date"].dt.strftime("%Y-%m-%d")
    top_peaks["available_beds"] = top_peaks["bed_capacity"] - top_peaks["occupied_beds"]
    st.dataframe(
        top_peaks[["census_date", "occupied_beds", "bed_capacity", "available_beds", "occupancy_pct"]],
        width="stretch",
    )

with tab3:
    if not dq_df.empty:
        st.dataframe(dq_df, width="stretch")
    else:
        st.info("Data quality report not found.")