"""Automated pytest suite verifying EduPro data integrity, joins, KPIs, and filters."""

from __future__ import annotations

import pandas as pd
import pytest

from src.data_utils import (
    AGE_BAND_ORDER,
    apply_filters,
    assign_age_group,
    build_integrated_data,
    compute_category_popularity_index,
    compute_kpis,
    compute_user_concentration,
)


@pytest.fixture(scope="module")
def edupro_data():
    return build_integrated_data()


def test_age_group_boundaries():
    assert assign_age_group(15) == "<18"
    assert assign_age_group(17) == "<18"
    assert assign_age_group(18) == "18–25"
    assert assign_age_group(25) == "18–25"
    assert assign_age_group(26) == "26–35"
    assert assign_age_group(35) == "26–35"
    assert assign_age_group(36) == "36–45"
    assert assign_age_group(45) == "36–45"
    assert assign_age_group(46) == "45+"


def test_referential_integrity_and_zero_nulls(edupro_data):
    users, courses, merged, _, audit = edupro_data
    assert audit["users_rows"] == 3000
    assert audit["courses_rows"] == 60
    assert audit["transactions_rows"] == 10000
    assert audit["merged_rows"] == 10000
    assert audit["users_nulls"] == 0
    assert audit["courses_nulls"] == 0
    assert audit["transactions_nulls"] == 0
    assert audit["orphan_user_tx"] == 0
    assert audit["orphan_course_tx"] == 0
    assert audit["repeat_user_course_pairs"] == 0
    assert set(merged["AgeGroup"].cat.categories) == set(AGE_BAND_ORDER)


def test_kpis_match_expected_totals(edupro_data):
    _, _, merged, _, _ = edupro_data
    kpis = compute_kpis(merged)
    assert kpis["total_enrollments"] == 10000
    assert kpis["unique_learners"] == 3000
    assert kpis["unique_courses"] == 60
    assert kpis["female_enrollments"] + kpis["male_enrollments"] == 10000
    assert kpis["avg_courses_per_learner"] == pytest.approx(3.33, abs=0.01)
    assert kpis["top_category"] == "Data Science"


def test_category_popularity_index_averages_to_100(edupro_data):
    _, courses, merged, _, _ = edupro_data
    idx_df = compute_category_popularity_index(merged, courses)
    assert len(idx_df) == 12
    assert idx_df["Enrollments"].sum() == 10000
    assert idx_df["PopularityIndex"].mean() == pytest.approx(100.0, abs=0.2)


def test_user_concentration_metrics_bounded(edupro_data):
    _, _, merged, _, _ = edupro_data
    conc = compute_user_concentration(merged)
    assert 0.0 < conc["gini"] < 1.0
    assert conc["top_20pct_share"] > conc["top_10pct_share"]
    assert conc["distribution"]["Learners"].sum() == 3000


def test_apply_filters_narrows_correctly(edupro_data):
    _, _, merged, _, _ = edupro_data
    sub = apply_filters(
        merged,
        age_groups=["26–35"],
        genders=["Female"],
        categories=["Data Science"],
        levels=["Beginner"],
        course_types=["Free"],
        date_range=(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-06-30")),
    )
    assert not sub.empty
    assert (sub["AgeGroup"].astype(str) == "26–35").all()
    assert (sub["Gender"] == "Female").all()
    assert (sub["CourseCategory"] == "Data Science").all()
    assert (sub["CourseLevel"].astype(str) == "Beginner").all()
    assert (sub["CourseType"].astype(str) == "Free").all()
    assert sub["TransactionDate"].max() <= pd.Timestamp("2025-06-30")
