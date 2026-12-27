"""Interactive Streamlit Analytics Dashboard for EduPro Learner Intelligence."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from src.data_utils import (
    AGE_BAND_ORDER,
    LEVEL_ORDER,
    TYPE_ORDER,
    apply_filters,
    build_integrated_data,
    compute_category_popularity_index,
    compute_kpis,
    compute_user_concentration,
)

# ---------------------------------------------------------------------------
# Page config & custom styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="EduPro | Learner Demographics & Enrollment Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container { padding-top: 1.5rem; padding-bottom: 2.5rem; }
      div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #d7e4e1;
        border-top: 3px solid #0f766e;
        border-radius: 12px;
        padding: 12px 13px;
        box-shadow: 0 1px 4px rgba(15, 36, 33, 0.04);
      }
      div[data-testid="stMetric"] label,
      div[data-testid="stMetric"] label p {
        color: #4b635e !important;
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        line-height: 1.2 !important;
      }
      div[data-testid="stMetric"] div[data-testid="stMetricValue"],
      div[data-testid="stMetric"] div[data-testid="stMetricValue"] > div {
        color: #0f2421 !important;
        font-size: 1.32rem !important;
        font-weight: 800 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        line-height: 1.2 !important;
      }
      .hero-banner {
        background: linear-gradient(125deg, #0f3d38 0%, #0f766e 60%, #14b8a6 100%);
        color: #ffffff;
        border-radius: 16px;
        padding: 22px 28px;
        margin-bottom: 18px;
      }
      .hero-banner h1 {
        margin: 0 0 4px 0;
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -0.02em;
      }
      .hero-banner p {
        margin: 0;
        font-size: 0.94rem;
        color: #dff5f1;
      }
      .insight-box {
        background: #f0fdfa;
        border-left: 4px solid #0f766e;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0 14px 0;
        color: #134e4a;
        font-size: 0.92rem;
      }
      .warning-box {
        background: #fffbeb;
        border-left: 4px solid #d97706;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0 14px 0;
        color: #92400e;
        font-size: 0.92rem;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

COLOR_TEAL = "#0f766e"
COLOR_BLUE = "#2563eb"
COLOR_AMBER = "#d97706"
GENDER_COLORS = {"Female": "#0f766e", "Male": "#2563eb"}
LEVEL_COLORS = {"Beginner": "#14b8a6", "Intermediate": "#f59e0b", "Advanced": "#1e3a8a"}
TYPE_COLORS = {"Free": "#0f766e", "Paid": "#d97706"}


@st.cache_data(show_spinner=False)
def load_all():
    return build_integrated_data()


users_df, courses_df, merged_df, teachers_df, audit = load_all()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎓 EduPro Analytics")
    st.caption("Descriptive Learner Intelligence · 2025")
    st.divider()

    st.markdown("### Filters")
    active_age_options = [g for g in AGE_BAND_ORDER if g in merged_df["AgeGroup"].astype(str).unique()]
    sel_age = st.multiselect(
        "Age Group",
        options=active_age_options,
        default=active_age_options,
        help="Note: Observed learner ages span 15–35; bands 36–45 and 45+ have 0 learners.",
    )

    gender_options = sorted(merged_df["Gender"].unique().tolist())
    sel_gender = st.multiselect("Gender", options=gender_options, default=gender_options)

    category_options = sorted(merged_df["CourseCategory"].unique().tolist())
    sel_categories = st.multiselect(
        "Course Category",
        options=category_options,
        default=category_options,
    )

    sel_levels = st.multiselect(
        "Course Level",
        options=LEVEL_ORDER,
        default=LEVEL_ORDER,
    )

    sel_types = st.multiselect(
        "Course Type",
        options=TYPE_ORDER,
        default=TYPE_ORDER,
    )

    min_date = merged_df["TransactionDate"].min().date()
    max_date = merged_df["TransactionDate"].max().date()
    sel_dates = st.date_input(
        "Enrollment Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    st.divider()
    st.markdown("**Dataset Snapshot**")
    st.caption(
        f"• Users: **{audit['users_rows']:,}** (Ages {audit['age_min']}–{audit['age_max']})\n"
        f"• Courses: **{audit['courses_rows']}** across 12 categories\n"
        f"• Enrollments: **{audit['transactions_rows']:,}** ({audit['date_min']} to {audit['date_max']})\n"
        f"• Referential integrity: **100% clean**"
    )

# Apply filters safely
date_tuple = sel_dates if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else (min_date, max_date)
filtered = apply_filters(
    merged_df,
    age_groups=sel_age,
    genders=sel_gender,
    categories=sel_categories,
    levels=sel_levels,
    course_types=sel_types,
    date_range=date_tuple,
)

# ---------------------------------------------------------------------------
# Header banner & KPI strip
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-banner">
      <h1>Learner Demographics &amp; Course Enrollment Behavior Analysis</h1>
      <p>EduPro Online Learning Platform · Descriptive Analytics Dashboard for Education &amp; Public-Sector Stakeholders</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No enrollments match the current filter selection. Please widen one or more sidebar filters.")
    st.stop()

kpis = compute_kpis(filtered)
cat_index = compute_category_popularity_index(filtered, courses_df)
concentration = compute_user_concentration(filtered)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Enrollments", f"{kpis['total_enrollments']:,}", f"{kpis['unique_courses']} courses", delta_color="off", delta_arrow="off")
k2.metric("Unique Learners", f"{kpis['unique_learners']:,}", f"{kpis['avg_courses_per_learner']:.2f} / learner", delta_color="off", delta_arrow="off")
k3.metric("Gender Ratio (F:M)", f"{kpis['female_to_male_ratio']:.2f}:1", f"{kpis['female_share_pct']}% Female", delta_color="off", delta_arrow="off")
k4.metric("Top Age Band", kpis["top_age_group"], f"{kpis['top_age_enrollments']:,} total", delta_color="off", delta_arrow="off")
k5.metric("Top Category", kpis["top_category"], f"{kpis['top_category_share_pct']}% share", delta_color="off", delta_arrow="off")

st.write("")

# ---------------------------------------------------------------------------
# Navigation tabs
# ---------------------------------------------------------------------------
tab_overview, tab_age, tab_gender, tab_courses, tab_behavior, tab_data = st.tabs([
    "📊 Overview",
    "👥 Age & Demographics",
    "⚧ Gender Preferences",
    "📚 Categories & Levels",
    "🔥 Behavior & Heatmaps",
    "🗂 Data & Findings",
])

# ---------------------------------------------------------------------------
# TAB 1: Overview
# ---------------------------------------------------------------------------
with tab_overview:
    c_left, c_right = st.columns([1.35, 1])
    with c_left:
        monthly = (
            filtered.groupby("Month")["TransactionID"]
            .count()
            .reset_index(name="Enrollments")
            .sort_values("Month")
        )
        fig_month = px.area(
            monthly,
            x="Month",
            y="Enrollments",
            markers=True,
            title="Monthly Enrollment Trend",
            color_discrete_sequence=[COLOR_TEAL],
        )
        fig_month.update_layout(
            height=340,
            margin=dict(t=42, b=30, l=40, r=20),
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Month",
            yaxis_title="Enrollments",
        )
        st.plotly_chart(fig_month, width="stretch")

    with c_right:
        lvl_counts = (
            filtered.groupby("CourseLevel", observed=False)["TransactionID"]
            .count()
            .reindex(LEVEL_ORDER)
            .fillna(0)
            .reset_index(name="Enrollments")
        )
        fig_lvl = px.pie(
            lvl_counts,
            names="CourseLevel",
            values="Enrollments",
            hole=0.55,
            title="Level Preference Distribution",
            color="CourseLevel",
            color_discrete_map=LEVEL_COLORS,
        )
        fig_lvl.update_traces(textinfo="percent+label")
        fig_lvl.update_layout(height=340, margin=dict(t=42, b=20, l=10, r=10), showlegend=False)
        st.plotly_chart(fig_lvl, width="stretch")

    c1, c2 = st.columns([1.3, 1])
    with c1:
        top_cats = cat_index.sort_values("Enrollments", ascending=True)
        fig_cat_ov = px.bar(
            top_cats,
            x="Enrollments",
            y="CourseCategory",
            orientation="h",
            color="PopularityIndex",
            color_continuous_scale="Teal",
            title="Category Popularity (Color = Demand Index, 100 = Avg)",
            hover_data=["EnrollmentSharePct", "AvgPerCourse", "PopularityIndex"],
        )
        fig_cat_ov.update_layout(
            height=390,
            margin=dict(t=42, b=30, l=10, r=20),
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_colorbar_title="Index",
        )
        st.plotly_chart(fig_cat_ov, width="stretch")

    with c2:
        st.markdown("### Key Executive Takeaways")
        st.markdown(
            f"""
            <div class="insight-box">
              <strong>1. Gender Parity Achieved:</strong> Female learners account for
              <b>{kpis['female_share_pct']}%</b> of enrollments vs. <b>{kpis['male_share_pct']}%</b> male
              (ratio <b>{kpis['female_to_male_ratio']:.3f}:1</b>), indicating balanced platform reach.
            </div>
            <div class="warning-box">
              <strong>2. Mid-Career &amp; Senior Gap:</strong> 100% of learners in EduPro's dataset are aged
              <b>15–35</b>. The <b>36–45</b> and <b>45+</b> bands record <b>zero</b> enrollments — a major
              outreach opportunity for lifelong learning programs.
            </div>
            <div class="insight-box">
              <strong>3. Power-Learner Concentration:</strong> Top <b>10%</b> of learners drive
              <b>{concentration['top_10pct_share']}%</b> of enrollments (Top 20%: <b>{concentration['top_20pct_share']}%</b>),
              while <b>{concentration['single_course_pct']}%</b> take only <b>1 course</b> (Gini = <b>{concentration['gini']}</b>).
            </div>
            <div class="insight-box">
              <strong>4. Access &amp; Demand:</strong> <b>Free</b> courses drive
              <b>{kpis['free_course_share_pct']}%</b> of enrollments, and <b>{kpis['top_category']}</b> leads
              category demand at <b>{kpis['top_category_share_pct']}%</b> share.
            </div>
            """,
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 2: Age & Demographics
# ---------------------------------------------------------------------------
with tab_age:
    # Include all standard bands so 0-count 36–45 and 45+ stay visible!
    std_age_enr = (
        filtered.groupby("AgeGroup", observed=False)["TransactionID"]
        .count()
        .reindex(AGE_BAND_ORDER, fill_value=0)
        .reset_index(name="Enrollments")
    )
    std_age_learners = (
        filtered.groupby("AgeGroup", observed=False)["UserID"]
        .nunique()
        .reindex(AGE_BAND_ORDER, fill_value=0)
        .reset_index(name="UniqueLearners")
    )
    age_tbl = std_age_enr.merge(std_age_learners, on="AgeGroup")
    age_tbl["AvgCoursesPerLearner"] = age_tbl.apply(
        lambda r: round(r["Enrollments"] / r["UniqueLearners"], 2) if r["UniqueLearners"] > 0 else 0.0,
        axis=1,
    )

    col_a, col_b = st.columns(2)
    with col_a:
        unique_users_filtered = filtered.drop_duplicates("UserID")
        fig_hist = px.histogram(
            unique_users_filtered,
            x="Age",
            nbins=21,
            color="Gender",
            barmode="overlay",
            opacity=0.72,
            title=f"Learner Age Distribution (n = {len(unique_users_filtered):,} unique learners)",
            color_discrete_map=GENDER_COLORS,
        )
        fig_hist.update_layout(height=360, plot_bgcolor="rgba(0,0,0,0)", bargap=0.08)
        st.plotly_chart(fig_hist, width="stretch")

    with col_b:
        fig_band = px.bar(
            age_tbl,
            x="AgeGroup",
            y="Enrollments",
            text="Enrollments",
            color="Enrollments",
            color_continuous_scale=["#cbd5e1", COLOR_TEAL],
            title="Enrollments by Standard Age Band (Including 36–45 & 45+ Coverage)",
        )
        fig_band.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig_band.update_layout(
            height=360,
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            yaxis_range=[0, max(10, age_tbl["Enrollments"].max() * 1.18)],
        )
        st.plotly_chart(fig_band, width="stretch")

    col_c, col_d = st.columns([1.15, 1])
    with col_c:
        fine = (
            filtered.groupby("FineAgeGroup", observed=True)
            .agg(Enrollments=("TransactionID", "count"), UniqueLearners=("UserID", "nunique"))
            .reset_index()
        )
        fine["AvgCourses"] = (fine["Enrollments"] / fine["UniqueLearners"]).round(2)
        fig_fine = px.bar(
            fine,
            x="FineAgeGroup",
            y="Enrollments",
            text="AvgCourses",
            title="Zoomed-In Active Age Bands (15–35) with Avg Courses/Learner",
            color_discrete_sequence=[COLOR_BLUE],
        )
        fig_fine.update_traces(texttemplate="Avg %{text:.2f}/user", textposition="outside")
        fig_fine.update_layout(
            height=340,
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_range=[0, max(10, fine["Enrollments"].max() * 1.22)],
            xaxis_title="Age Band (Years)",
        )
        st.plotly_chart(fig_fine, width="stretch")

    with col_d:
        st.markdown("#### Standard Age-Band Summary")
        st.dataframe(age_tbl, width="stretch", hide_index=True)
        st.markdown(
            """
            <div class="warning-box">
              <strong>Coverage Observation:</strong> Adults aged <b>36+</b> are absent from the dataset
              (observed range: 15–35 years; mean 24.97 yrs). Targeted public-sector and mid-career
              reskilling campaigns are recommended to broaden age inclusivity.
            </div>
            """,
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 3: Gender Preferences
# ---------------------------------------------------------------------------
with tab_gender:
    g1, g2 = st.columns(2)
    with g1:
        g_lvl = (
            filtered.groupby(["Gender", "CourseLevel"], observed=False)["TransactionID"]
            .count()
            .reset_index(name="Enrollments")
        )
        g_lvl["SharePct"] = g_lvl.groupby("Gender")["Enrollments"].transform(
            lambda s: (s / s.sum() * 100).round(2) if s.sum() > 0 else 0
        )
        fig_gl = px.bar(
            g_lvl,
            x="Gender",
            y="SharePct",
            color="CourseLevel",
            barmode="stack",
            text="SharePct",
            title="Course Level Preference by Gender (%)",
            color_discrete_map=LEVEL_COLORS,
            category_orders={"CourseLevel": LEVEL_ORDER},
        )
        fig_gl.update_traces(texttemplate="%{text:.1f}%", textposition="inside")
        fig_gl.update_layout(height=360, plot_bgcolor="rgba(0,0,0,0)", yaxis_title="Share (%)")
        st.plotly_chart(fig_gl, width="stretch")

    with g2:
        g_type = (
            filtered.groupby(["Gender", "CourseType"], observed=False)["TransactionID"]
            .count()
            .reset_index(name="Enrollments")
        )
        g_type["SharePct"] = g_type.groupby("Gender")["Enrollments"].transform(
            lambda s: (s / s.sum() * 100).round(2) if s.sum() > 0 else 0
        )
        fig_gt = px.bar(
            g_type,
            x="Gender",
            y="SharePct",
            color="CourseType",
            barmode="group",
            text="SharePct",
            title="Free vs Paid Course Selection by Gender (%)",
            color_discrete_map=TYPE_COLORS,
        )
        fig_gt.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_gt.update_layout(
            height=360,
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Share (%)",
            yaxis_range=[0, 82],
        )
        st.plotly_chart(fig_gt, width="stretch")

    g_cat = (
        filtered.groupby(["CourseCategory", "Gender"])["TransactionID"]
        .count()
        .reset_index(name="Enrollments")
    )
    g_cat["SharePct"] = g_cat.groupby("CourseCategory")["Enrollments"].transform(
        lambda s: (s / s.sum() * 100).round(2) if s.sum() > 0 else 0
    )
    fig_gc = px.bar(
        g_cat,
        y="CourseCategory",
        x="SharePct",
        color="Gender",
        orientation="h",
        barmode="stack",
        text="SharePct",
        title="Gender Split Within Every Course Category (%)",
        color_discrete_map=GENDER_COLORS,
    )
    fig_gc.add_vline(x=50, line_dash="dash", line_color="#1e293b", annotation_text="50% parity")
    fig_gc.update_traces(texttemplate="%{text:.1f}%", textposition="inside")
    fig_gc.update_layout(height=420, plot_bgcolor="rgba(0,0,0,0)", xaxis_title="Share (%)")
    st.plotly_chart(fig_gc, width="stretch")

    # Live chi-square test readout on filtered slice
    if filtered["Gender"].nunique() == 2 and filtered["CourseCategory"].nunique() >= 2:
        ct = pd.crosstab(filtered["Gender"], filtered["CourseCategory"])
        chi2, p_val, dof, _ = stats.chi2_contingency(ct)
        st.markdown(
            f"""
            <div class="insight-box">
              <strong>Statistical Check (Gender × Course Category):</strong>
              χ² = <b>{chi2:.2f}</b> (df = {dof}), p = <b>{p_val:.4f}</b> —
              {"statistically significant difference detected." if p_val < 0.05 else "no statistically significant gender gap in category selection (α = 0.05)."}
            </div>
            """,
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# TAB 4: Categories & Levels
# ---------------------------------------------------------------------------
with tab_courses:
    st.markdown("#### Category Popularity Index Table (100 = Catalog Average per Course)")
    st.dataframe(cat_index, width="stretch", hide_index=True)

    c_l, c_r = st.columns(2)
    with c_l:
        lvl_type = (
            filtered.groupby(["CourseLevel", "CourseType"], observed=False)["TransactionID"]
            .count()
            .reset_index(name="Enrollments")
        )
        fig_lt = px.bar(
            lvl_type,
            x="CourseLevel",
            y="Enrollments",
            color="CourseType",
            barmode="group",
            text="Enrollments",
            title="Course Level × Access Type (Free vs Paid)",
            color_discrete_map=TYPE_COLORS,
            category_orders={"CourseLevel": LEVEL_ORDER},
        )
        fig_lt.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig_lt.update_layout(
            height=360,
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_range=[0, max(10, lvl_type["Enrollments"].max() * 1.2)],
        )
        st.plotly_chart(fig_lt, width="stretch")

    with c_r:
        top_n = st.slider("Number of Top/Bottom Courses", min_value=5, max_value=15, value=10)
        course_stats = (
            filtered.groupby(
                ["CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel"],
                observed=True,
            )["TransactionID"]
            .count()
            .reset_index(name="Enrollments")
            .sort_values("Enrollments", ascending=False)
        )
        fig_top = px.bar(
            course_stats.head(top_n).sort_values("Enrollments", ascending=True),
            x="Enrollments",
            y="CourseName",
            color="CourseCategory",
            orientation="h",
            title=f"Top {top_n} Most-Enrolled Courses",
            hover_data=["CourseType", "CourseLevel"],
        )
        fig_top.update_layout(height=360, plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
        st.plotly_chart(fig_top, width="stretch")

    st.markdown(f"#### Bottom {top_n} Least-Enrolled Courses")
    st.dataframe(course_stats.tail(top_n).sort_values("Enrollments"), width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# TAB 5: Behavior & Heatmaps
# ---------------------------------------------------------------------------
with tab_behavior:
    b1, b2, b3, b4 = st.columns(4)
    b1.metric("Engagement Gini", f"{concentration['gini']:.3f}", "0 = equal, 1 = skewed")
    b2.metric("Top 10% Learner Share", f"{concentration['top_10pct_share']}%", "of all enrollments")
    b3.metric("Single-Course Learners", f"{concentration['single_course_pct']}%", f"Median: {concentration['median_enrollments_user']:.0f} course")
    b4.metric("Power Learners (5+)", f"{concentration['power_learners_5plus_pct']}%", f"Max: {concentration['max_enrollments_user']} courses")

    active_bands = [g for g in AGE_BAND_ORDER if g in filtered["AgeGroup"].astype(str).unique()]
    if active_bands and filtered["CourseCategory"].nunique() >= 1:
        heat_mode = st.radio(
            "Heatmap Metric",
            ["Row-Normalized % (Share within Age Band)", "Raw Enrollment Counts"],
            horizontal=True,
        )
        ct_raw = pd.crosstab(filtered["AgeGroup"], filtered["CourseCategory"]).reindex(active_bands)
        if heat_mode.startswith("Row"):
            ct_plot = (ct_raw.div(ct_raw.sum(axis=1), axis=0) * 100).round(2)
            text_fmt = ".1f"
            label_name = "% of Age Band"
        else:
            ct_plot = ct_raw
            text_fmt = "d"
            label_name = "Enrollments"

        fig_heat = px.imshow(
            ct_plot,
            text_auto=text_fmt,
            aspect="auto",
            color_continuous_scale="YlGnBu",
            title=f"Age Group × Course Category Heatmap ({label_name})",
            labels=dict(x="Course Category", y="Age Band", color=label_name),
        )
        fig_heat.update_layout(height=360, margin=dict(t=46, b=40, l=20, r=20))
        st.plotly_chart(fig_heat, width="stretch")

    col_h1, col_h2 = st.columns(2)
    with col_h1:
        dist = concentration["distribution"]
        fig_dist = px.bar(
            dist,
            x="EnrollmentsPerUser",
            y="Learners",
            title="Courses Enrolled per Learner (Engagement Skew)",
            color_discrete_sequence=[COLOR_TEAL],
        )
        fig_dist.add_vline(
            x=kpis["avg_courses_per_learner"],
            line_dash="dash",
            line_color="#e07a5f",
            annotation_text=f"Mean {kpis['avg_courses_per_learner']:.2f}",
        )
        fig_dist.update_layout(height=350, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_dist, width="stretch")

    with col_h2:
        age_lvl = (
            filtered.groupby(["AgeGroup", "CourseLevel"], observed=False)["TransactionID"]
            .count()
            .reset_index(name="Enrollments")
        )
        age_lvl = age_lvl[age_lvl["AgeGroup"].astype(str).isin(active_bands)]
        age_lvl["SharePct"] = age_lvl.groupby("AgeGroup", observed=True)["Enrollments"].transform(
            lambda s: (s / s.sum() * 100).round(2) if s.sum() > 0 else 0
        )
        fig_al = px.bar(
            age_lvl,
            x="AgeGroup",
            y="SharePct",
            color="CourseLevel",
            barmode="stack",
            text="SharePct",
            title="Beginner vs Intermediate vs Advanced by Age Band (%)",
            color_discrete_map=LEVEL_COLORS,
            category_orders={"CourseLevel": LEVEL_ORDER},
        )
        fig_al.update_traces(texttemplate="%{text:.1f}%", textposition="inside")
        fig_al.update_layout(height=350, plot_bgcolor="rgba(0,0,0,0)", yaxis_title="Share (%)")
        st.plotly_chart(fig_al, width="stretch")

# ---------------------------------------------------------------------------
# TAB 6: Data Explorer & Quality Audit
# ---------------------------------------------------------------------------
with tab_data:
    st.markdown("### Data Quality & Referential Integrity Audit")
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Users PK Unique", "Yes" if audit["users_pk_unique"] else "No", f"{audit['users_nulls']} nulls")
    d2.metric("Courses PK Unique", "Yes" if audit["courses_pk_unique"] else "No", f"{audit['courses_nulls']} nulls")
    d3.metric("Orphan Foreign Keys", f"{audit['orphan_user_tx'] + audit['orphan_course_tx']}", "UserID & CourseID")
    d4.metric("Repeat (User, Course)", f"{audit['repeat_user_course_pairs']}", "0 duplicate enrollments")

    if audit["course_level_label_mismatches"]:
        st.markdown("#### Catalog Metadata Anomaly Check (Title vs. CourseLevel Label)")
        st.dataframe(pd.DataFrame(audit["course_level_label_mismatches"]), width="stretch", hide_index=True)

    st.markdown(f"### Filtered Enrollment Explorer ({len(filtered):,} rows)")
    display_cols = [
        "TransactionID", "TransactionDate", "UserID", "Age", "AgeGroup",
        "Gender", "CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel",
    ]
    st.dataframe(filtered[display_cols].head(500), width="stretch", hide_index=True)

    csv_bytes = filtered[display_cols].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="⬇️ Download Filtered Dataset (CSV)",
        data=csv_bytes,
        file_name="edupro_filtered_enrollments.csv",
        mime="text/csv",
    )

st.divider()
st.caption(
    "EduPro Descriptive Learner Intelligence Dashboard · Built with Python, pandas, SciPy, Plotly & Streamlit · "
    "Data Source: EduPro Official Dataset (Users, Courses, Transactions; Jan–Dec 2025)"
)
