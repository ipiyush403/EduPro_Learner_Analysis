"""Data loading, cleaning, integration, and KPI helpers for EduPro analysis."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET_PATH = PROJECT_ROOT / "data" / "EduPro_Dataset.xlsx"

AGE_BAND_ORDER = ["<18", "18–25", "26–35", "36–45", "45+"]
LEVEL_ORDER = ["Beginner", "Intermediate", "Advanced"]
TYPE_ORDER = ["Free", "Paid"]


def assign_age_group(age: int | float) -> str:
    """Segment learner age into standard EduPro demographic bands."""
    if age < 18:
        return "<18"
    if age <= 25:
        return "18–25"
    if age <= 35:
        return "26–35"
    if age <= 45:
        return "36–45"
    return "45+"


def assign_fine_age_group(age: int | float) -> str:
    """Finer age bands aligned with the observed 15–35 learner range."""
    if age <= 17:
        return "15–17"
    if age <= 21:
        return "18–21"
    if age <= 25:
        return "22–25"
    if age <= 30:
        return "26–30"
    return "31–35"


def load_raw_tables(dataset_path: Path | str = DEFAULT_DATASET_PATH) -> dict[str, pd.DataFrame]:
    """Load Users, Courses, Transactions (and Teachers if present) from the Excel workbook."""
    path = Path(dataset_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at {path}")

    sheets = pd.read_excel(path, sheet_name=None, engine="openpyxl")
    required = {"Users", "Courses", "Transactions"}
    missing = required - set(sheets.keys())
    if missing:
        raise ValueError(f"Workbook missing required sheet(s): {', '.join(sorted(missing))}")
    return sheets


def build_integrated_data(
    dataset_path: Path | str = DEFAULT_DATASET_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Integrate Users <-> Transactions <-> Courses and return clean tables + audit stats."""
    sheets = load_raw_tables(dataset_path)
    users = sheets["Users"].copy()
    courses = sheets["Courses"].copy()
    transactions = sheets["Transactions"].copy()
    teachers = sheets["Teachers"].copy() if "Teachers" in sheets else pd.DataFrame()

    # Standardize key types & whitespace
    for col in ("UserID", "UserName", "Gender"):
        if col in users.columns:
            users[col] = users[col].astype(str).str.strip()
    users["Age"] = pd.to_numeric(users["Age"], errors="coerce")

    for col in ("CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel"):
        if col in courses.columns:
            courses[col] = courses[col].astype(str).str.strip()

    for col in ("TransactionID", "UserID", "CourseID"):
        if col in transactions.columns:
            transactions[col] = transactions[col].astype(str).str.strip()
    transactions["TransactionDate"] = pd.to_datetime(
        transactions["TransactionDate"], errors="coerce"
    )

    # Derived learner age bands
    users["AgeGroup"] = users["Age"].apply(assign_age_group)
    users["AgeGroup"] = pd.Categorical(
        users["AgeGroup"], categories=AGE_BAND_ORDER, ordered=True
    )
    users["FineAgeGroup"] = users["Age"].apply(assign_fine_age_group)
    users["FineAgeGroup"] = pd.Categorical(
        users["FineAgeGroup"],
        categories=["15–17", "18–21", "22–25", "26–30", "31–35"],
        ordered=True,
    )

    # Referential integrity audit before joining
    orphan_user_tx = int((~transactions["UserID"].isin(users["UserID"])).sum())
    orphan_course_tx = int((~transactions["CourseID"].isin(courses["CourseID"])).sum())
    orphan_teacher_tx = (
        int((~transactions["TeacherID"].astype(str).isin(teachers["TeacherID"].astype(str))).sum())
        if not teachers.empty and "TeacherID" in transactions.columns
        else 0
    )
    inactive_users = int((~users["UserID"].isin(transactions["UserID"])).sum())
    zero_enrollment_courses = int((~courses["CourseID"].isin(transactions["CourseID"])).sum())
    repeat_user_course_pairs = int(transactions.duplicated(subset=["UserID", "CourseID"]).sum())

    # Join Users <-> Transactions <-> Courses (inner join guarantees full attribute consistency)
    merged = (
        transactions[["TransactionID", "UserID", "CourseID", "TransactionDate"]]
        .merge(
            users[["UserID", "UserName", "Age", "AgeGroup", "FineAgeGroup", "Gender"]],
            on="UserID",
            how="inner",
        )
        .merge(
            courses[["CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel"]],
            on="CourseID",
            how="inner",
        )
    )
    merged["AgeGroup"] = pd.Categorical(
        merged["AgeGroup"], categories=AGE_BAND_ORDER, ordered=True
    )
    merged["CourseLevel"] = pd.Categorical(
        merged["CourseLevel"], categories=LEVEL_ORDER, ordered=True
    )
    merged["CourseType"] = pd.Categorical(
        merged["CourseType"], categories=TYPE_ORDER, ordered=True
    )
    merged["Month"] = merged["TransactionDate"].dt.to_period("M").astype(str)
    merged["MonthName"] = merged["TransactionDate"].dt.strftime("%b %Y")
    merged["Quarter"] = "Q" + merged["TransactionDate"].dt.quarter.astype(str)
    merged["DayOfWeek"] = merged["TransactionDate"].dt.day_name()

    # Check label-consistency quirks (e.g., "Advanced" in course name but Beginner level)
    level_mismatches = courses[
        (courses["CourseName"].str.contains("Advanced", case=False) & (courses["CourseLevel"] == "Beginner"))
        | (courses["CourseName"].str.contains("Beginner|Basics|Introduction", case=False) & (courses["CourseLevel"] == "Advanced"))
    ][["CourseID", "CourseName", "CourseLevel"]].to_dict(orient="records")

    audit = {
        "users_rows": int(len(users)),
        "courses_rows": int(len(courses)),
        "transactions_rows": int(len(transactions)),
        "teachers_rows": int(len(teachers)),
        "merged_rows": int(len(merged)),
        "users_nulls": int(users[["UserID", "UserName", "Age", "Gender"]].isna().sum().sum()),
        "courses_nulls": int(courses[["CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel"]].isna().sum().sum()),
        "transactions_nulls": int(transactions[["TransactionID", "UserID", "CourseID", "TransactionDate"]].isna().sum().sum()),
        "users_pk_unique": bool(users["UserID"].is_unique),
        "courses_pk_unique": bool(courses["CourseID"].is_unique),
        "transactions_pk_unique": bool(transactions["TransactionID"].is_unique),
        "duplicate_transactions": int(transactions.duplicated().sum()),
        "orphan_user_tx": orphan_user_tx,
        "orphan_course_tx": orphan_course_tx,
        "orphan_teacher_tx": orphan_teacher_tx,
        "inactive_users": inactive_users,
        "zero_enrollment_courses": zero_enrollment_courses,
        "repeat_user_course_pairs": repeat_user_course_pairs,
        "date_min": merged["TransactionDate"].min().strftime("%Y-%m-%d"),
        "date_max": merged["TransactionDate"].max().strftime("%Y-%m-%d"),
        "age_min": int(users["Age"].min()),
        "age_max": int(users["Age"].max()),
        "age_mean": round(float(users["Age"].mean()), 2),
        "age_median": float(users["Age"].median()),
        "age_std": round(float(users["Age"].std()), 2),
        "course_level_label_mismatches": level_mismatches,
    }

    return users, courses, merged, teachers, audit


def apply_filters(
    df: pd.DataFrame,
    age_groups: list[str] | None = None,
    genders: list[str] | None = None,
    categories: list[str] | None = None,
    levels: list[str] | None = None,
    course_types: list[str] | None = None,
    date_range: tuple[Any, Any] | None = None,
) -> pd.DataFrame:
    """Filter the integrated enrollments dataframe by user-selected dimensions."""
    out = df
    if age_groups:
        out = out[out["AgeGroup"].astype(str).isin(age_groups)]
    if genders:
        out = out[out["Gender"].isin(genders)]
    if categories:
        out = out[out["CourseCategory"].isin(categories)]
    if levels:
        out = out[out["CourseLevel"].astype(str).isin(levels)]
    if course_types:
        out = out[out["CourseType"].astype(str).isin(course_types)]
    if date_range and len(date_range) == 2 and date_range[0] and date_range[1]:
        start = pd.Timestamp(date_range[0])
        end = pd.Timestamp(date_range[1])
        out = out[(out["TransactionDate"] >= start) & (out["TransactionDate"] <= end)]
    return out


def compute_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute core EduPro descriptive KPIs from the filtered enrollments table."""
    total_enrollments = int(len(df))
    unique_learners = int(df["UserID"].nunique()) if total_enrollments else 0
    unique_courses = int(df["CourseID"].nunique()) if total_enrollments else 0
    avg_courses_per_learner = (
        round(total_enrollments / unique_learners, 2) if unique_learners else 0.0
    )

    if total_enrollments:
        gender_counts = df["Gender"].value_counts()
        female_enr = int(gender_counts.get("Female", 0))
        male_enr = int(gender_counts.get("Male", 0))
        female_share = round(female_enr / total_enrollments * 100, 2)
        male_share = round(male_enr / total_enrollments * 100, 2)
        gender_ratio = round(female_enr / male_enr, 3) if male_enr > 0 else float("inf")

        top_age_grp = df["AgeGroup"].astype(str).value_counts().index[0]
        top_age_count = int(df["AgeGroup"].astype(str).value_counts().iloc[0])
        top_cat = df["CourseCategory"].value_counts().index[0]
        top_cat_share = round(df["CourseCategory"].value_counts().iloc[0] / total_enrollments * 100, 2)
        top_level = df["CourseLevel"].astype(str).value_counts().index[0]
        top_level_share = round(df["CourseLevel"].astype(str).value_counts().iloc[0] / total_enrollments * 100, 2)
        free_share = round((df["CourseType"].astype(str) == "Free").mean() * 100, 2)
    else:
        female_enr = male_enr = top_age_count = 0
        female_share = male_share = gender_ratio = top_cat_share = top_level_share = free_share = 0.0
        top_age_grp = top_cat = top_level = "—"

    return {
        "total_enrollments": total_enrollments,
        "unique_learners": unique_learners,
        "unique_courses": unique_courses,
        "avg_courses_per_learner": avg_courses_per_learner,
        "female_enrollments": female_enr,
        "male_enrollments": male_enr,
        "female_share_pct": female_share,
        "male_share_pct": male_share,
        "female_to_male_ratio": gender_ratio,
        "top_age_group": str(top_age_grp),
        "top_age_enrollments": top_age_count,
        "top_category": str(top_cat),
        "top_category_share_pct": top_cat_share,
        "top_level": str(top_level),
        "top_level_share_pct": top_level_share,
        "free_course_share_pct": free_share,
    }


def compute_category_popularity_index(df: pd.DataFrame, courses: pd.DataFrame) -> pd.DataFrame:
    """Category demand normalized by number of courses in that category (100 = average)."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "CourseCategory", "Courses", "Enrollments",
                "EnrollmentSharePct", "AvgPerCourse", "PopularityIndex",
            ]
        )
    cat_courses = (
        courses.groupby("CourseCategory", as_index=False)["CourseID"]
        .nunique()
        .rename(columns={"CourseID": "Courses"})
    )
    cat_enr = (
        df.groupby("CourseCategory", as_index=False)["TransactionID"]
        .count()
        .rename(columns={"TransactionID": "Enrollments"})
    )
    out = cat_courses.merge(cat_enr, on="CourseCategory", how="left").fillna({"Enrollments": 0})
    out["Enrollments"] = out["Enrollments"].astype(int)
    total = out["Enrollments"].sum()
    out["EnrollmentSharePct"] = (out["Enrollments"] / total * 100).round(2) if total > 0 else 0.0
    out["AvgPerCourse"] = (out["Enrollments"] / out["Courses"]).round(1)
    overall_avg = out["AvgPerCourse"].mean()
    out["PopularityIndex"] = (
        (out["AvgPerCourse"] / overall_avg * 100).round(1) if overall_avg > 0 else 0.0
    )
    return out.sort_values("Enrollments", ascending=False).reset_index(drop=True)


def compute_user_concentration(df: pd.DataFrame) -> dict[str, Any]:
    """Compute Pareto / engagement concentration metrics across active learners."""
    if df.empty:
        return {
            "gini": 0.0,
            "top_10pct_share": 0.0,
            "top_20pct_share": 0.0,
            "single_course_pct": 0.0,
            "power_learners_5plus_pct": 0.0,
            "max_enrollments_user": 0,
            "median_enrollments_user": 0.0,
            "distribution": pd.DataFrame(columns=["EnrollmentsPerUser", "Learners"]),
        }

    counts = df.groupby("UserID")["TransactionID"].count().sort_values(ascending=False)
    n_users = len(counts)
    total = counts.sum()
    top_10_n = max(1, int(np.ceil(n_users * 0.10)))
    top_20_n = max(1, int(np.ceil(n_users * 0.20)))

    # Gini coefficient on learner enrollment counts
    vals = np.sort(counts.to_numpy(dtype=float))
    index = np.arange(1, n_users + 1)
    gini = float((np.sum((2 * index - n_users - 1) * vals)) / (n_users * np.sum(vals)))

    dist = (
        counts.value_counts()
        .sort_index()
        .rename_axis("EnrollmentsPerUser")
        .reset_index(name="Learners")
    )

    return {
        "gini": round(gini, 3),
        "top_10pct_share": round(float(counts.iloc[:top_10_n].sum() / total * 100), 2),
        "top_20pct_share": round(float(counts.iloc[:top_20_n].sum() / total * 100), 2),
        "single_course_pct": round(float((counts == 1).mean() * 100), 2),
        "power_learners_5plus_pct": round(float((counts >= 5).mean() * 100), 2),
        "max_enrollments_user": int(counts.max()),
        "median_enrollments_user": float(counts.median()),
        "distribution": dist,
    }
