"""
Org Design & Workforce Insights Dashboard
=========================================
Streamlit app for exploring organizational structure of a (synthetic) company:
headcount, spans of control, reporting layers, skills coverage, and
what-if restructuring scenarios.

Run locally:
    streamlit run app.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------
# Page config & data
# ----------------------------------------------------------------------

st.set_page_config(page_title="Org Design & Workforce Insights",
                   page_icon="🏢", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "employees.csv"

LEVEL_ORDER = ["CEO", "VP", "Director", "Manager", "Team Lead",
               "Senior IC", "Mid IC", "Junior IC"]
IC_LEVELS = {"Senior IC", "Mid IC", "Junior IC"}


@st.cache_data
def load_data() -> pd.DataFrame:
    # Self-heal: regenerate the synthetic dataset if the CSV is missing
    # (e.g., fresh clone without running generate_data.py first).
    if not DATA_PATH.exists():
        import generate_data
        generate_data.main()

    df = pd.read_csv(DATA_PATH, parse_dates=["hire_date"])
    df["layer"] = df["level"].map(
        {lvl: i + 1 for i, lvl in enumerate(LEVEL_ORDER)})
    df["tenure_years"] = (pd.Timestamp.today() - df["hire_date"]).dt.days / 365.25
    return df


df = load_data()

# ----------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------

st.sidebar.header("Filters")
active_only = st.sidebar.checkbox("Active employees only", value=True)

dept_filter = st.sidebar.multiselect(
    "Department", sorted(df["department"].unique()))
loc_filter = st.sidebar.multiselect(
    "Location", sorted(df["location"].unique()))

view = df.copy()
if active_only:
    view = view[view["status"] == "Active"]
if dept_filter:
    view = view[view["department"].isin(dept_filter)]
if loc_filter:
    view = view[view["location"].isin(loc_filter)]

# ----------------------------------------------------------------------
# Derived org metrics
# ----------------------------------------------------------------------

active = view[view["status"] == "Active"]

# Span of control = number of direct reports per manager-level employee
direct_reports = active["manager_id"].dropna().value_counts()
span = direct_reports.rename_axis("emp_id").reset_index(name="direct_reports")
people_mgrs = active[active["emp_id"].isin(span["emp_id"])].copy()
people_mgrs = people_mgrs.merge(span, on="emp_id", how="left")

# Reporting depth: walk manager_id chain (small dataset, memoized walk)
mgr_map = active.set_index("emp_id")["manager_id"].to_dict()


def depth(emp_id, _cache={}):
    if emp_id in _cache:
        return _cache[emp_id]
    mid = mgr_map.get(emp_id)
    d = 1 if pd.isna(mid) or mid is None else 1 + depth(mid, _cache)
    _cache[emp_id] = d
    return d


if len(active):
    active = active.copy()
    active["reporting_depth"] = [depth(e) for e in active["emp_id"]]

avg_span = people_mgrs["direct_reports"].mean() if len(people_mgrs) else 0
max_depth = active["reporting_depth"].max() if len(active) else 0
mgr_ratio = (len(people_mgrs) / len(active) * 100) if len(active) else 0

# ----------------------------------------------------------------------
# Header + KPI row
# ----------------------------------------------------------------------

st.title("🏢 Org Design & Workforce Insights")
st.caption(
    "Interactive organizational design dashboard built with Python, Pandas, "
    "Plotly and Streamlit. **All data is synthetic** — created for portfolio "
    "demonstration purposes only."
)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Headcount (active)", len(active))
k2.metric("People Managers", len(people_mgrs))
k3.metric("Avg. Span of Control", f"{avg_span:.1f}")
k4.metric("Max Reporting Depth", f"{max_depth} layers")
k5.metric("Mgr : IC Ratio", f"{mgr_ratio:.0f}%")

st.divider()

# ----------------------------------------------------------------------
# Tabs
# ----------------------------------------------------------------------

tab_overview, tab_structure, tab_skills, tab_scenarios = st.tabs(
    ["📊 Overview", "🧱 Org Structure", "🧠 Skills Coverage", "⚖️ Restructuring Scenarios"])

# --- Tab 1: Overview ---------------------------------------------------
with tab_overview:
    c1, c2 = st.columns(2)

    with c1:
        by_dept = (active.groupby("department", as_index=False)
                   .agg(headcount=("emp_id", "count"),
                        avg_salary=("salary_k", "mean")))
        by_dept = by_dept.sort_values("headcount", ascending=True)
        fig = px.bar(by_dept, x="headcount", y="department", orientation="h",
                     color="headcount", color_continuous_scale="Teal",
                     title="Headcount by Department")
        fig.update_layout(showlegend=False, height=420)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        by_loc = active.groupby("location", as_index=False)["emp_id"].count()
        by_loc.columns = ["location", "headcount"]
        fig = px.pie(by_loc, names="location", values="headcount", hole=0.45,
                     title="Headcount by Location",
                     color_discrete_sequence=px.colors.sequential.Teal)
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        hire = (active.assign(year=active["hire_date"].dt.year)
                .groupby("year", as_index=False)["emp_id"].count())
        hire.columns = ["year", "hires"]
        fig = px.line(hire, x="year", y="hires", markers=True,
                      title="Hiring Trend by Year")
        fig.update_traces(line_color="#0d7377")
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.histogram(active, x="tenure_years", nbins=20,
                           title="Tenure Distribution (years)",
                           color_discrete_sequence=["#14919B"])
        st.plotly_chart(fig, use_container_width=True)

# --- Tab 2: Org Structure ----------------------------------------------
with tab_structure:
    c1, c2 = st.columns([1, 1])

    with c1:
        lvl_counts = (active.groupby("level", as_index=False)["emp_id"]
                      .count().rename(columns={"emp_id": "headcount"}))
        lvl_counts["level"] = pd.Categorical(lvl_counts["level"],
                                             categories=LEVEL_ORDER, ordered=True)
        lvl_counts = lvl_counts.sort_values("level")
        fig = px.bar(lvl_counts, x="level", y="headcount",
                     title="Headcount by Level (org pyramid)",
                     color="headcount", color_continuous_scale="Teal")
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        depth_counts = (active.groupby("reporting_depth", as_index=False)
                        ["emp_id"].count().rename(columns={"emp_id": "headcount"}))
        fig = px.bar(depth_counts, x="reporting_depth", y="headcount",
                     title="Employees by Reporting Depth (1 = CEO)",
                     color="headcount", color_continuous_scale="Teal")
        fig.update_layout(height=400, xaxis_title="Layers below CEO")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Span of Control by Department")
    if len(people_mgrs):
        span_dept = (people_mgrs.groupby("department", as_index=False)
                     .agg(avg_span=("direct_reports", "mean"),
                          managers=("emp_id", "count")))
        span_dept = span_dept.sort_values("avg_span", ascending=False)
        fig = px.bar(span_dept, x="department", y="avg_span",
                     hover_data=["managers"],
                     title="Average Direct Reports per Manager",
                     color="avg_span", color_continuous_scale="Teal")
        fig.add_hline(y=avg_span, line_dash="dot",
                      annotation_text=f"Company avg: {avg_span:.1f}")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No managers in current filter.")

    st.subheader("Manager Explorer")
    if len(people_mgrs):
        mgr_table = people_mgrs[["emp_id", "name", "department", "level",
                                 "direct_reports"]].sort_values(
            "direct_reports", ascending=False)
        st.dataframe(mgr_table, use_container_width=True, height=300,
                     hide_index=True)
    else:
        st.info("No managers in current filter.")

# --- Tab 3: Skills Coverage ---------------------------------------------
with tab_skills:
    st.caption("Each employee carries 3 skills. The heatmap shows how many "
               "active employees hold each skill in each department — gaps "
               "show where capability is thin.")

    skills_expanded = active.assign(
        skill=active["skills"].str.split(", ")).explode("skill")
    pivot = (skills_expanded.pivot_table(index="skill", columns="department",
                                         values="emp_id", aggfunc="count",
                                         fill_value=0))
    if len(pivot):
        fig = px.imshow(pivot, text_auto=True, aspect="auto",
                        color_continuous_scale="Teal",
                        title="Skills Coverage Heatmap (employee count)")
        st.plotly_chart(fig, use_container_width=True)

        skill_totals = pivot.sum(axis=1).sort_values(ascending=False)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Strongest skills (company-wide)**")
            st.dataframe(skill_totals.head(8).rename("employees"),
                         use_container_width=True)
        with c2:
            st.markdown("**Thinnest skills (single points of failure)**")
            thin = skill_totals.tail(8).rename("employees")
            st.dataframe(thin, use_container_width=True)
    else:
        st.info("No data in current filter.")

# --- Tab 4: Restructuring Scenarios -------------------------------------
with tab_scenarios:
    st.markdown(
        "Compare the **current organization** against two fictional "
        "restructuring scenarios. Metrics update live so you can see how "
        "each option changes layers, spans and cost."
    )

    scenario = st.radio(
        "Scenario",
        ["Current (baseline)", "Scenario A — Flatten by one layer",
         "Scenario B — Consolidate small teams"],
        horizontal=True,
    )

    sim = active.copy()

    if scenario.startswith("Scenario A"):
        # Remove Team Lead layer: direct reports of TLs move up to TL's manager
        tl_ids = set(sim.loc[sim["level"] == "Team Lead", "emp_id"])
        # Map each TL to their manager (before we drop TLs)
        tl_to_manager = sim.set_index("emp_id").loc[list(tl_ids), "manager_id"].to_dict()
        # For employees whose manager is a TL, reassign to TL's manager
        mask = sim["manager_id"].isin(tl_ids)
        sim.loc[mask, "manager_id"] = sim.loc[mask, "manager_id"].map(tl_to_manager)
        # Drop TL layer
        sim = sim[sim["level"] != "Team Lead"].copy()

    elif scenario.startswith("Scenario B"):
        # Merge departments with < 30 active employees into "Shared Services"
        small_depts = sim["department"].value_counts()
        small_depts = small_depts[small_depts < 30].index.tolist()
        sim.loc[sim["department"].isin(small_depts), "department"] = "Shared Services"

    # Recompute metrics for the scenario
    s_reports = sim["manager_id"].dropna().value_counts()
    s_span = s_reports.mean() if len(s_reports) else 0

    s_mgr_map = sim.set_index("emp_id")["manager_id"].to_dict()
    _c = {}

    def s_depth(e):
        if e in _c:
            return _c[e]
        m = s_mgr_map.get(e)
        d = 1 if m is None or pd.isna(m) else 1 + s_depth(m)
        _c[e] = d
        return d

    if len(sim):
        sim["s_depth"] = [s_depth(e) for e in sim["emp_id"]]
        s_max_depth = sim["s_depth"].max()
    else:
        s_max_depth = 0

    s_cost = sim["salary_k"].sum()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Headcount", len(sim),
              delta=f"{len(sim) - len(active):+d}" if len(active) else None)
    m2.metric("Avg. Span", f"{s_span:.1f}",
              delta=f"{s_span - avg_span:+.1f}" if avg_span else None)
    m3.metric("Max Depth", f"{s_max_depth}",
              delta=f"{s_max_depth - max_depth:+d}" if max_depth else None)
    m4.metric("Payroll ($k)", f"{s_cost:,.0f}")

    c1, c2 = st.columns(2)
    with c1:
        sd = (sim.groupby("department", as_index=False)["emp_id"].count()
              .rename(columns={"emp_id": "headcount"}))
        fig = px.bar(sd, x="headcount", y="department", orientation="h",
                     color="headcount", color_continuous_scale="Purples",
                     title=f"Headcount by Department — {scenario}")
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        sd2 = (sim.groupby("level", as_index=False)["emp_id"].count()
               .rename(columns={"emp_id": "headcount"}))
        sd2["level"] = pd.Categorical(sd2["level"], categories=LEVEL_ORDER,
                                      ordered=True)
        sd2 = sd2.sort_values("level")
        fig = px.bar(sd2, x="level", y="headcount",
                     title=f"Level Mix — {scenario}",
                     color="headcount", color_continuous_scale="Purples")
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)

# ----------------------------------------------------------------------
# Footer
# ----------------------------------------------------------------------

st.divider()
st.caption("Built with Python · Pandas · Plotly · Streamlit | Data generated "
           "by `generate_data.py` (seeded, reproducible, fully synthetic).")
