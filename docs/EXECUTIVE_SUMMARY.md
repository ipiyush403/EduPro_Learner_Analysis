# Executive Summary — EduPro Learner Demographics & Enrollment Analysis

**Prepared for:** Government & Education Stakeholders (Unified Mentor | Toronto Government Parks, Forestry & Recreation Context)  
**Prepared by:** Piyush Singh, Data Analyst Intern  
**Reporting Period:** January 1 – December 30, 2025  
**Source Data:** 3,000 Learners · 60 Courses · 10,000 Enrollments (100% Referentially Clean)

---

## Purpose

To provide **evidence-based, non-predictive learner intelligence** describing who uses EduPro, what subjects and skill levels learners choose, and where inclusion or engagement gaps exist—supporting equitable public-sector education planning and program design.

---

## At-a-Glance KPIs

| KPI | Value | Stakeholder Takeaway |
| --- | --- | --- |
| **Total Enrollments** | **10,000** | Steady monthly volume (762–899/month) |
| **Unique Active Learners** | **3,000** | 100% of registered users enrolled in ≥1 course |
| **Gender Participation Ratio (F:M)** | **1.032 : 1** | Near-perfect gender equity (50.8% F / 49.2% M) |
| **Dominant Age Band** | **26–35 yrs (48.0%)** | Zero participation above age 35 (`36–45`, `45+` = 0%) |
| **Top Category (Index)** | **Data Science (109.9)** | 916 enrollments (9.16% share) |
| **Course Access Mix** | **64.0% Free / 36.0% Paid** | Free courses average 168.5 vs. 163.5 Paid enrollments |
| **Level Preference Split** | **35.7% Beg / 29.5% Int / 34.8% Adv** | Balanced demand across skill levels |
| **Avg Courses / Learner** | **3.33** *(Median: 1.0)* | High skew: Top 10% generate **42.3%** of enrollments |

---

## Top 4 Findings

1. **Strong Gender Equity Across All Domains:** Female and male learners participate at virtually identical rates (`3.34` vs. `3.33` courses/learner, *p* = 0.265) and show no statistically significant differences in category, level, or Free/Paid selection.
2. **Critical Age Inclusivity Gap (36+ Absent):** Every learner in the 2025 dataset falls between **15 and 35 years** (mean **24.97**). Adults aged `36–45` and `45+` are completely absent—highlighting a major opportunity for lifelong-learning and community outreach programs.
3. **Bimodal Engagement & Retention Opportunity:** Over half of learners (**54.0%**, 1,620 users) take only **one course**, while a highly active core (**15.1%**, 453 users) takes **10–16 courses** (Gini = **0.546**). Bridging the drop-off after Course 1 can significantly increase program impact without acquiring new users.
4. **Uniform Demand Anchored by Data Science & Free Access:** Category demand is well balanced (all 12 categories hold 8.1%–9.2% share), led by **Data Science** (`+9.9%` above average) and **Finance** (`+3.7%`). Three catalog entries (`CR00004`, `CR00006`, `CR00053`) have mismatched title/level tags that should be corrected.

---

## Priority Action Plan

| Priority | Initiative | Target Outcome |
| --- | --- | --- |
| **1 — High** | Launch **36+ & Mid-Career Outreach** via community hubs & public notices | Establish measurable enrollment in `36–45` and `45+` bands |
| **2 — High** | Introduce **Guided 3-Course Pathways** (Beginner → Intermediate → Advanced) | Reduce single-course drop-off (currently 54.0%) |
| **3 — Medium** | Expand **Data Science & Finance** micro-courses; review low-uptake Paid courses | Align public offerings with highest learner demand |
| **4 — Quick Win** | Audit & correct **3 mismatched `CourseLevel` tags** (`CR00004`, `CR00006`, `CR00053`) | Ensure accurate difficulty filtering for learners |
| **5 — Governance** | Track **course completion & post-course outcomes** alongside enrollments | Measure real learning impact beyond sign-ups |

---

## Companion Deliverables

- **Interactive Live Dashboard:** `app.py` (Streamlit + Plotly, dynamic filters by Age, Gender, Category, Level, Type & Date)
- **Full Research Paper:** [RESEARCH_PAPER.md](RESEARCH_PAPER.md) (with statistical tests & 8 figures)
- **Data Model & Integrity Audit:** [ER_DIAGRAM.md](ER_DIAGRAM.md)
