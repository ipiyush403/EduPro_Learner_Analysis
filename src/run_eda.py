"""Reproducible EDA, statistical tests, and figure generation for EduPro."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

from src.data_utils import (
    AGE_BAND_ORDER,
    LEVEL_ORDER,
    PROJECT_ROOT,
    build_integrated_data,
    compute_category_popularity_index,
    compute_kpis,
    compute_user_concentration,
)

FIG_DIR = PROJECT_ROOT / "docs" / "figures"
TABLE_DIR = PROJECT_ROOT / "docs" / "tables"

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.dpi": 160,
    "savefig.bbox": "tight",
    "font.family": "DejaVu Sans",
    "axes.titleweight": "bold",
    "axes.titlesize": 12.5,
})

TEAL = "#0f766e"
DARK_TEAL = "#134e4a"
BLUE = "#2563eb"
CORAL = "#e07a5f"
AMBER = "#d97706"
SLATE = "#64748b"
PALETTE_GENDER = {"Female": "#0f766e", "Male": "#2563eb"}
PALETTE_LEVEL = {"Beginner": "#14b8a6", "Intermediate": "#f59e0b", "Advanced": "#1e3a8a"}


def cramers_v(table: pd.DataFrame) -> float:
    chi2, _, _, _ = stats.chi2_contingency(table)
    n = table.to_numpy().sum()
    r, k = table.shape
    denom = n * min(r - 1, k - 1)
    return float(np.sqrt(chi2 / denom)) if denom > 0 else 0.0


def run_chi_square(df: pd.DataFrame, row_col: str, col_col: str) -> dict[str, Any]:
    ct = pd.crosstab(df[row_col], df[col_col])
    # Drop all-zero rows/cols for valid chi-square
    ct = ct.loc[(ct.sum(axis=1) > 0), (ct.sum(axis=0) > 0)]
    chi2, p_val, dof, _ = stats.chi2_contingency(ct)
    return {
        "row": row_col,
        "col": col_col,
        "chi2": round(float(chi2), 3),
        "p_value": round(float(p_val), 4),
        "dof": int(dof),
        "cramers_v": round(cramers_v(ct), 4),
        "significant_at_0_05": bool(p_val < 0.05),
    }


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)

    users, courses, merged, teachers, audit = build_integrated_data()
    kpis = compute_kpis(merged)
    cat_index = compute_category_popularity_index(merged, courses)
    concentration = compute_user_concentration(merged)

    # Save summary CSV tables
    cat_index.to_csv(TABLE_DIR / "category_popularity.csv", index=False)
    age_summary = (
        users.groupby("AgeGroup", observed=False)["UserID"]
        .count()
        .rename("UniqueLearners")
        .to_frame()
        .join(
            merged.groupby("AgeGroup", observed=False)["TransactionID"]
            .count()
            .rename("Enrollments")
        )
        .fillna(0)
        .astype(int)
        .reset_index()
    )
    age_summary["LearnerSharePct"] = (age_summary["UniqueLearners"] / len(users) * 100).round(2)
    age_summary["EnrollmentSharePct"] = (age_summary["Enrollments"] / len(merged) * 100).round(2)
    age_summary["AvgCoursesPerLearner"] = np.where(
        age_summary["UniqueLearners"] > 0,
        (age_summary["Enrollments"] / age_summary["UniqueLearners"]).round(2),
        0.0,
    )
    age_summary.to_csv(TABLE_DIR / "age_group_summary.csv", index=False)

    fine_age_summary = (
        users.groupby("FineAgeGroup", observed=False)["UserID"]
        .count()
        .rename("UniqueLearners")
        .to_frame()
        .join(
            merged.groupby("FineAgeGroup", observed=False)["TransactionID"]
            .count()
            .rename("Enrollments")
        )
        .fillna(0)
        .astype(int)
        .reset_index()
    )
    fine_age_summary["AvgCoursesPerLearner"] = (
        fine_age_summary["Enrollments"] / fine_age_summary["UniqueLearners"]
    ).round(2)
    fine_age_summary.to_csv(TABLE_DIR / "fine_age_summary.csv", index=False)

    gender_summary = (
        users.groupby("Gender")["UserID"]
        .count()
        .rename("UniqueLearners")
        .to_frame()
        .join(merged.groupby("Gender")["TransactionID"].count().rename("Enrollments"))
        .reset_index()
    )
    gender_summary["LearnerSharePct"] = (gender_summary["UniqueLearners"] / len(users) * 100).round(2)
    gender_summary["EnrollmentSharePct"] = (gender_summary["Enrollments"] / len(merged) * 100).round(2)
    gender_summary["AvgCoursesPerLearner"] = (
        gender_summary["Enrollments"] / gender_summary["UniqueLearners"]
    ).round(2)
    gender_summary.to_csv(TABLE_DIR / "gender_summary.csv", index=False)

    level_summary = (
        courses.groupby("CourseLevel")["CourseID"]
        .nunique()
        .rename("Courses")
        .to_frame()
        .join(merged.groupby("CourseLevel", observed=False)["TransactionID"].count().rename("Enrollments"))
        .reindex(LEVEL_ORDER)
        .reset_index()
    )
    level_summary["EnrollmentSharePct"] = (level_summary["Enrollments"] / len(merged) * 100).round(2)
    level_summary["AvgPerCourse"] = (level_summary["Enrollments"] / level_summary["Courses"]).round(1)
    level_summary.to_csv(TABLE_DIR / "level_summary.csv", index=False)

    type_summary = (
        courses.groupby("CourseType")["CourseID"]
        .nunique()
        .rename("Courses")
        .to_frame()
        .join(merged.groupby("CourseType", observed=False)["TransactionID"].count().rename("Enrollments"))
        .reset_index()
    )
    type_summary["EnrollmentSharePct"] = (type_summary["Enrollments"] / len(merged) * 100).round(2)
    type_summary["AvgPerCourse"] = (type_summary["Enrollments"] / type_summary["Courses"]).round(1)
    type_summary.to_csv(TABLE_DIR / "type_summary.csv", index=False)

    # Top and bottom courses
    course_enr = (
        merged.groupby(["CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel"], observed=True)["TransactionID"]
        .count()
        .rename("Enrollments")
        .reset_index()
        .sort_values("Enrollments", ascending=False)
    )
    course_enr.to_csv(TABLE_DIR / "course_enrollments.csv", index=False)

    # Monthly trend
    monthly = (
        merged.groupby("Month")["TransactionID"]
        .count()
        .rename("Enrollments")
        .reset_index()
        .sort_values("Month")
    )
    monthly.to_csv(TABLE_DIR / "monthly_trend.csv", index=False)

    # Statistical tests
    chi_tests = [
        run_chi_square(merged, "AgeGroup", "CourseCategory"),
        run_chi_square(merged, "AgeGroup", "CourseLevel"),
        run_chi_square(merged, "AgeGroup", "CourseType"),
        run_chi_square(merged, "Gender", "CourseCategory"),
        run_chi_square(merged, "Gender", "CourseLevel"),
        run_chi_square(merged, "Gender", "CourseType"),
        run_chi_square(merged, "CourseLevel", "CourseType"),
    ]
    user_enr = (
        merged.groupby("UserID")["TransactionID"]
        .count()
        .rename("Enrollments")
        .reset_index()
        .merge(users[["UserID", "Age", "AgeGroup", "Gender"]], on="UserID")
    )
    f_enr = user_enr[user_enr["Gender"] == "Female"]["Enrollments"]
    m_enr = user_enr[user_enr["Gender"] == "Male"]["Enrollments"]
    mw_stat, mw_p = stats.mannwhitneyu(f_enr, m_enr, alternative="two-sided")

    active_age_groups = [
        grp["Enrollments"].to_numpy()
        for _, grp in user_enr.groupby("AgeGroup", observed=True)
        if len(grp) > 0
    ]
    kw_stat, kw_p = stats.kruskal(*active_age_groups)

    # Age × Category heatmap table (row-normalized %)
    age_cat_counts = pd.crosstab(merged["AgeGroup"], merged["CourseCategory"]).reindex(
        ["<18", "18–25", "26–35"]
    )
    age_cat_pct = age_cat_counts.div(age_cat_counts.sum(axis=1), axis=0) * 100

    # Gender × Level table
    gen_lvl_counts = pd.crosstab(merged["Gender"], merged["CourseLevel"]).reindex(columns=LEVEL_ORDER)
    gen_lvl_pct = gen_lvl_counts.div(gen_lvl_counts.sum(axis=1), axis=0) * 100

    # Age × Level table
    age_lvl_counts = pd.crosstab(merged["AgeGroup"], merged["CourseLevel"]).reindex(
        index=["<18", "18–25", "26–35"], columns=LEVEL_ORDER
    )
    age_lvl_pct = age_lvl_counts.div(age_lvl_counts.sum(axis=1), axis=0) * 100

    # Gender × Category table
    gen_cat_counts = pd.crosstab(merged["CourseCategory"], merged["Gender"])
    gen_cat_pct = gen_cat_counts.div(gen_cat_counts.sum(axis=1), axis=0) * 100

    # ------------------------------------------------------------------
    # Figures
    # ------------------------------------------------------------------
    # Fig 1: Learner Age Distribution & Age Band Participation
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
    sns.histplot(users["Age"], bins=21, kde=True, color=TEAL, edgecolor="white", ax=axes[0])
    axes[0].axvline(users["Age"].mean(), color=CORAL, linestyle="--", linewidth=1.8, label=f"Mean: {users['Age'].mean():.1f} yrs")
    axes[0].set_title("Learner Age Distribution (n = 3,000)")
    axes[0].set_xlabel("Age (Years)")
    axes[0].set_ylabel("Number of Learners")
    axes[0].legend()

    bar_colors = [TEAL if v > 0 else "#cbd5e1" for v in age_summary["Enrollments"]]
    bars = axes[1].bar(age_summary["AgeGroup"], age_summary["Enrollments"], color=bar_colors)
    axes[1].set_title("Enrollments by Standard Age Band")
    axes[1].set_xlabel("Age Band")
    axes[1].set_ylabel("Total Enrollments")
    for b, val in zip(bars, age_summary["Enrollments"]):
        axes[1].text(b.get_x() + b.get_width() / 2, val + 120, f"{val:,}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    axes[1].set_ylim(0, max(age_summary["Enrollments"]) * 1.16)
    fig.suptitle("EduPro Learner Demographics & Age-Band Reach", fontsize=14, fontweight="bold", y=1.02)
    plt.savefig(FIG_DIR / "fig1_age_demographics.png")
    plt.close()

    # Fig 2: Gender Distribution & Avg Courses per Learner
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.2))
    g_bars = axes[0].bar(gender_summary["Gender"], gender_summary["Enrollments"], color=[PALETTE_GENDER[g] for g in gender_summary["Gender"]], width=0.55)
    axes[0].set_title("Total Enrollments by Gender")
    axes[0].set_ylabel("Enrollments")
    for b, row in zip(g_bars, gender_summary.itertuples()):
        axes[0].text(b.get_x() + b.get_width() / 2, row.Enrollments + 100, f"{row.Enrollments:,}\n({row.EnrollmentSharePct}%)", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
    axes[0].set_ylim(0, max(gender_summary["Enrollments"]) * 1.22)

    a_bars = axes[1].bar(gender_summary["Gender"], gender_summary["AvgCoursesPerLearner"], color=[PALETTE_GENDER[g] for g in gender_summary["Gender"]], width=0.55)
    axes[1].set_title("Average Courses per Learner by Gender")
    axes[1].set_ylabel("Avg Courses / Learner")
    for b, row in zip(a_bars, gender_summary.itertuples()):
        axes[1].text(b.get_x() + b.get_width() / 2, row.AvgCoursesPerLearner + 0.08, f"{row.AvgCoursesPerLearner:.2f}", ha="center", va="bottom", fontsize=10, fontweight="bold")
    axes[1].set_ylim(0, max(gender_summary["AvgCoursesPerLearner"]) * 1.25)
    fig.suptitle("Gender Participation & Engagement Parity", fontsize=14, fontweight="bold", y=1.02)
    plt.savefig(FIG_DIR / "fig2_gender_participation.png")
    plt.close()

    # Fig 3: Course Category Popularity & Popularity Index
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    ci_plot = cat_index.sort_values("Enrollments", ascending=True)
    colors = [TEAL if idx >= 100 else "#94a3b8" for idx in ci_plot["PopularityIndex"]]
    bars = ax.barh(ci_plot["CourseCategory"], ci_plot["Enrollments"], color=colors)
    avg_line = ci_plot["Enrollments"].mean()
    ax.axvline(avg_line, color=CORAL, linestyle="--", linewidth=1.6, label=f"Mean ({avg_line:.0f} enrollments)")
    for b, row in zip(bars, ci_plot.itertuples()):
        ax.text(row.Enrollments + 12, b.get_y() + b.get_height() / 2, f"{row.Enrollments:,} ({row.EnrollmentSharePct}% | Index {row.PopularityIndex})", va="center", fontsize=8.6)
    ax.set_title("Course Category Popularity & Demand Index (100 = Average)")
    ax.set_xlabel("Total Enrollments")
    ax.set_xlim(0, ci_plot["Enrollments"].max() * 1.32)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=1, frameon=True)
    plt.savefig(FIG_DIR / "fig3_category_popularity.png")
    plt.close()

    # Fig 4: Course Type & Level Distribution
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.3))
    l_bars = axes[0].bar(level_summary["CourseLevel"], level_summary["Enrollments"], color=[PALETTE_LEVEL[l] for l in level_summary["CourseLevel"]], width=0.58)
    axes[0].set_title("Enrollments by Course Level")
    axes[0].set_ylabel("Enrollments")
    for b, row in zip(l_bars, level_summary.itertuples()):
        axes[0].text(b.get_x() + b.get_width() / 2, row.Enrollments + 70, f"{row.Enrollments:,}\n({row.EnrollmentSharePct}%)", ha="center", va="bottom", fontsize=9, fontweight="bold")
    axes[0].set_ylim(0, max(level_summary["Enrollments"]) * 1.24)

    t_bars = axes[1].bar(type_summary["CourseType"], type_summary["AvgPerCourse"], color=[TEAL, AMBER], width=0.52)
    axes[1].set_title("Average Enrollments per Course: Free vs Paid")
    axes[1].set_ylabel("Avg Enrollments / Course")
    for b, row in zip(t_bars, type_summary.itertuples()):
        axes[1].text(b.get_x() + b.get_width() / 2, row.AvgPerCourse + 4, f"{row.AvgPerCourse:.1f}\n(Total: {row.Enrollments:,})", ha="center", va="bottom", fontsize=9, fontweight="bold")
    axes[1].set_ylim(0, max(type_summary["AvgPerCourse"]) * 1.28)
    fig.suptitle("Enrollment Mix by Difficulty Level & Access Type", fontsize=14, fontweight="bold", y=1.02)
    plt.savefig(FIG_DIR / "fig4_level_and_type.png")
    plt.close()

    # Fig 5: Age Group × Course Category Heatmap
    fig, ax = plt.subplots(figsize=(12.2, 4.2))
    sns.heatmap(
        age_cat_pct,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        linewidths=0.6,
        cbar_kws={"label": "% of Age Band Enrollments"},
        ax=ax,
    )
    ax.set_title("Age Group × Course Category Preference Share (% Within Each Age Band)")
    ax.set_xlabel("Course Category")
    ax.set_ylabel("Age Band")
    plt.xticks(rotation=30, ha="right")
    plt.savefig(FIG_DIR / "fig5_age_category_heatmap.png")
    plt.close()

    # Fig 6: Gender × Course Level & Age × Course Level
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3))
    gen_lvl_pct.plot(kind="bar", stacked=True, color=[PALETTE_LEVEL[c] for c in LEVEL_ORDER], ax=axes[0], width=0.55)
    axes[0].set_title("Course Level Share by Gender (%)")
    axes[0].set_ylabel("Share of Enrollments (%)")
    axes[0].set_xticklabels(axes[0].get_xticklabels(), rotation=0)
    axes[0].legend(title="Level", loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3)
    for c in axes[0].containers:
        axes[0].bar_label(c, fmt="%.1f%%", label_type="center", color="white", fontsize=9, fontweight="bold")

    age_lvl_pct.plot(kind="bar", stacked=True, color=[PALETTE_LEVEL[c] for c in LEVEL_ORDER], ax=axes[1], width=0.6)
    axes[1].set_title("Course Level Share by Active Age Band (%)")
    axes[1].set_ylabel("Share of Enrollments (%)")
    axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=0)
    axes[1].legend(title="Level", loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3)
    for c in axes[1].containers:
        axes[1].bar_label(c, fmt="%.1f%%", label_type="center", color="white", fontsize=9, fontweight="bold")
    fig.suptitle("Skill-Level Preferences Across Demographic Segments", fontsize=14, fontweight="bold", y=1.02)
    plt.savefig(FIG_DIR / "fig6_level_preferences.png")
    plt.close()

    # Fig 7: Behavioral Insights — Courses per Learner & Monthly Trend
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.3))
    dist = concentration["distribution"]
    axes[0].bar(dist["EnrollmentsPerUser"], dist["Learners"], color=TEAL, edgecolor="white")
    axes[0].axvline(kpis["avg_courses_per_learner"], color=CORAL, linestyle="--", linewidth=1.8, label=f"Mean: {kpis['avg_courses_per_learner']:.2f}")
    axes[0].set_title("Distribution of Courses Taken per Learner")
    axes[0].set_xlabel("Courses Enrolled per Learner")
    axes[0].set_ylabel("Number of Learners")
    axes[0].legend()

    axes[1].plot(monthly["Month"], monthly["Enrollments"], marker="o", linewidth=2.3, color=BLUE)
    axes[1].fill_between(monthly["Month"], monthly["Enrollments"], color=BLUE, alpha=0.10)
    axes[1].set_title("Monthly Course Enrollment Trend (2025)")
    axes[1].set_xlabel("Month")
    axes[1].set_ylabel("Enrollments")
    axes[1].tick_params(axis="x", rotation=40)
    axes[1].set_ylim(0, monthly["Enrollments"].max() * 1.18)
    fig.suptitle(f"Learner Engagement Distribution (Gini = {concentration['gini']}) & Seasonality", fontsize=14, fontweight="bold", y=1.02)
    plt.savefig(FIG_DIR / "fig7_behavior_and_trend.png")
    plt.close()

    # Fig 8: Gender Split Across Course Categories
    fig, ax = plt.subplots(figsize=(11.2, 5.2))
    order = gen_cat_pct.sort_values("Female", ascending=True).index
    g_plot = gen_cat_pct.loc[order]
    g_plot.plot(kind="barh", stacked=True, color=[PALETTE_GENDER["Female"], PALETTE_GENDER["Male"]], ax=ax, width=0.68)
    ax.axvline(50, color="#1e293b", linestyle="--", linewidth=1.2, label="50% Parity")
    for c in ax.containers:
        ax.bar_label(c, fmt="%.1f%%", label_type="center", color="white", fontsize=8.5, fontweight="bold")
    ax.set_title("Gender Split Within Each Course Category (%)")
    ax.set_xlabel("Share of Category Enrollments (%)")
    ax.set_ylabel("")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=3)
    plt.savefig(FIG_DIR / "fig8_gender_category_split.png")
    plt.close()

    summary = {
        "audit": audit,
        "kpis": kpis,
        "concentration": {k: v for k, v in concentration.items() if k != "distribution"},
        "chi_square_tests": chi_tests,
        "mann_whitney_gender_enrollments": {
            "statistic": round(float(mw_stat), 2),
            "p_value": round(float(mw_p), 4),
            "female_mean": round(float(f_enr.mean()), 3),
            "male_mean": round(float(m_enr.mean()), 3),
        },
        "kruskal_age_enrollments": {
            "statistic": round(float(kw_stat), 3),
            "p_value": round(float(kw_p), 4),
        },
        "age_summary": age_summary.to_dict(orient="records"),
        "fine_age_summary": fine_age_summary.to_dict(orient="records"),
        "gender_summary": gender_summary.to_dict(orient="records"),
        "level_summary": level_summary.to_dict(orient="records"),
        "type_summary": type_summary.to_dict(orient="records"),
        "category_popularity": cat_index.to_dict(orient="records"),
        "top_5_courses": course_enr.head(5).to_dict(orient="records"),
        "bottom_5_courses": course_enr.tail(5).sort_values("Enrollments").to_dict(orient="records"),
        "monthly_min": monthly.sort_values("Enrollments").iloc[0].to_dict(),
        "monthly_max": monthly.sort_values("Enrollments").iloc[-1].to_dict(),
    }
    (PROJECT_ROOT / "docs" / "eda_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    print("EDA COMPLETE!")
    print(f"Users={audit['users_rows']}, Courses={audit['courses_rows']}, Transactions={audit['transactions_rows']}")
    print("KPIs:", json.dumps(kpis, indent=2))
    print("Concentration:", json.dumps(summary["concentration"], indent=2))
    print("Chi-square tests:")
    for t in chi_tests:
        print(" ", t)
    print("Mann-Whitney (Gender vs enrollments/user):", summary["mann_whitney_gender_enrollments"])
    print("Kruskal-Wallis (AgeGroup vs enrollments/user):", summary["kruskal_age_enrollments"])
    print("Top 3 categories:", cat_index.head(3).to_dict(orient="records"))
    print("Bottom 3 categories:", cat_index.tail(3).to_dict(orient="records"))
    print("Top 5 courses:", summary["top_5_courses"])
    print("Bottom 5 courses:", summary["bottom_5_courses"])
    print("Age group summary:", summary["age_summary"])
    print("Fine age summary:", summary["fine_age_summary"])
    print("Gender summary:", summary["gender_summary"])
    print("Level summary:", summary["level_summary"])
    print("Type summary:", summary["type_summary"])
    print("Monthly min/max:", summary["monthly_min"], summary["monthly_max"])
    print("Level label mismatches:", audit["course_level_label_mismatches"])
    print("Repeat (UserID, CourseID) pairs:", audit["repeat_user_course_pairs"])


if __name__ == "__main__":
    main()
