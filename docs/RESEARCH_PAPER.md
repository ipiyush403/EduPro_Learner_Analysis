# Learner Demographics and Course Enrollment Behavior Analysis on EduPro

**Author:** Piyush Singh  
**Role:** Data Analyst Intern — Unified Mentor  
**Partner Context:** Toronto Government Parks, Forestry & Recreation  
**Date:** December 2026  
**Scope:** Descriptive Learner Intelligence (Non-Predictive, Non-Monetization)

---

## Abstract

Understanding *who* participates in online learning platforms and *how* they select courses is foundational for inclusive curriculum design, targeted outreach, and evidence-based education planning. This study performs a comprehensive descriptive analysis of **EduPro** using an integrated relational dataset of **3,000 learners**, **60 courses** across **12 subject categories**, and **10,000 course enrollments** recorded between **January 1, 2025 and December 30, 2025**. Data quality and referential integrity checks confirm zero missing values, zero orphan foreign keys, and zero duplicate `(UserID, CourseID)` enrollments. Results reveal **near-perfect gender parity** (Female: 50.78%, Male: 49.22%; F:M ratio = 1.032:1), a **critical demographic gap among adults aged 36 and older** (observed age span: 15–35 years, leaving `36–45` and `45+` at 0% representation), and a **pronounced bimodal engagement pattern** (Gini = 0.546) where **54.0% of learners take only one course** while the **top 10% generate 42.34% of all enrollments**. Chi-square tests of independence find no statistically significant differences in category, level, or access-type preferences by age band or gender (*p* > 0.13, Cramér's *V* ≤ 0.03), whereas the observed association between course level and access type (*χ²* = 93.19, *p* < 0.0001) mirrors catalog supply composition. Actionable recommendations focus on mid-career/senior outreach, single-course-to-multi-course retention pathways, catalog metadata governance, and targeted expansion of high-demand domains.

---

## 1. Introduction & Background

Digital learning platforms expand educational access across age cohorts, genders, and skill levels. However, institutions often hold transactional databases without translating them into structured learner intelligence. As a result, course planning, outreach, and resource allocation remain intuition-driven rather than evidence-based.

This study focuses strictly on **descriptive learner intelligence** for EduPro—answering five core questions without building predictive or monetization models:
1. What is the age distribution of learners on EduPro?
2. How does course enrollment vary across age groups?
3. Are there gender-based differences in course selection?
4. Which course categories attract the highest and lowest enrollments?
5. Do beginners prefer certain course types or difficulty levels?

---

## 2. Dataset Description & Data Quality Audit

The dataset (`EduPro_Dataset.xlsx`) comprises four sheets, with primary analysis integrating **`Users` ↔ `Transactions` ↔ `Courses`** via `UserID` and `CourseID`. Personally identifiable fields (`Email`) and financial/monetization fields (`Amount`, `CoursePrice`) are intentionally excluded from analytical modeling in accordance with project scope.

### 2.1 Schema & Integrity Summary

| Table | Rows | Primary Key Unique | Nulls (Core Fields) | Referential Status |
| --- | ---: | :---: | ---: | --- |
| `Users` | 3,000 | Yes | 0 | 0 inactive users |
| `Courses` | 60 | Yes | 0 | 0 zero-enrollment courses |
| `Transactions` | 10,000 | Yes | 0 | 0 orphan `UserID`, `CourseID`, or `TeacherID` |
| `Teachers` *(reference)* | 60 | Yes | 0 | Documented in `ER_DIAGRAM.md` |

- **Date Coverage:** `2025-01-01` through `2025-12-30` (364 active days across 12 calendar months).
- **Duplicate Check:** 0 exact duplicate transaction rows; 0 repeat `(UserID, CourseID)` re-enrollments.
- **Catalog Structure:** 12 balanced categories (5 courses each); 38 `Free` (63.33%) and 22 `Paid` (36.67%) courses; 21 `Beginner`, 18 `Intermediate`, and 21 `Advanced` courses.

### 2.2 Metadata Quality Findings

Programmatic consistency checks flagged **three title-vs-level label mismatches** in the `Courses` catalog:

| CourseID | CourseName | Assigned `CourseLevel` | Flagged Issue |
| --- | --- | --- | --- |
| `CR00004` | Advanced Python | `Beginner` | Title indicates advanced content |
| `CR00006` | Graphic Design Basics | `Advanced` | Title indicates introductory content |
| `CR00053` | React for Beginners | `Advanced` | Title indicates introductory content |

Correcting these tags before publishing learner-facing skill filters or pathway recommendations is advised.

---

## 3. Methodology

1. **Data Integration (`src/data_utils.py`):** Standardized string keys and date types, verified foreign-key integrity, and executed inner joins `Transactions ⋈ Users ⋈ Courses` yielding 10,000 consistent enrollment records.
2. **Demographic Segmentation:** Mapped learners into five standard age bands (`<18`, `18–25`, `26–35`, `36–45`, `45+`) plus finer observed-range cohorts (`15–17`, `18–21`, `22–25`, `26–30`, `31–35`).
3. **KPI Computation:** Computed Total Enrollments, Unique Learners, Average Courses per Learner, Gender Participation Ratio (F:M), Category Popularity Index (*normalized enrollment per course relative to catalog mean = 100*), and Level Preference Distribution.
4. **Statistical Testing (`src/run_eda.py`):** Applied Pearson's Chi-Square test of independence with Cramér's *V* effect size for categorical cross-tabulations, Mann–Whitney *U* for gender enrollment counts per learner, and Kruskal–Wallis *H* across active age bands (`α = 0.05`).
5. **Interactive Visualization:** Built a live 6-tab **Streamlit + Plotly** dashboard (`app.py`) supporting dynamic filtering by age band, gender, category, level, access type, and date range.

---

## 4. Exploratory Data Analysis & Key Findings

### 4.1 Learner Age Distribution & Participation Reach

Learner ages range from **15 to 35 years** (mean = **24.97**, median = **25.0**, SD = **6.05**). Within standard EduPro reporting bands:

| Age Band | Unique Learners | Learner Share | Enrollments | Enrollment Share | Avg Courses / Learner |
| --- | ---: | ---: | ---: | ---: | ---: |
| `<18` | 433 | 14.43% | 1,469 | 14.69% | 3.39 |
| `18–25` | 1,121 | 37.37% | 3,732 | 37.32% | 3.33 |
| `26–35` | 1,446 | 48.20% | 4,799 | 47.99% | 3.32 |
| `36–45` | **0** | **0.00%** | **0** | **0.00%** | — |
| `45+` | **0** | **0.00%** | **0** | **0.00%** | — |

Finer segmentation confirms balanced participation across the active 15–35 range: `15–17` (3.39 courses/learner), `18–21` (3.26), `22–25` (3.40), `26–30` (3.28), and `31–35` (3.36). However, the **complete absence of learners aged 36+** represents a critical gap in lifelong-learning inclusivity and public-sector outreach.

![EduPro Learner Demographics & Age-Band Reach](figures/fig1_age_demographics.png)

### 4.2 Gender Participation & Engagement Parity

| Gender | Unique Learners | Learner Share | Enrollments | Enrollment Share | Avg Courses / Learner |
| --- | ---: | ---: | ---: | ---: | ---: |
| Female | 1,520 | 50.67% | 5,078 | 50.78% | 3.34 |
| Male | 1,480 | 49.33% | 4,922 | 49.22% | 3.33 |

The **Gender Participation Ratio (Female : Male) is 1.032 : 1**. A Mann–Whitney *U* test comparing courses taken per learner confirms no statistically significant difference between genders (*U* = 1,148,924.0, *p* = 0.2653).

![Gender Participation & Engagement Parity](figures/fig2_gender_participation.png)

![Gender Split Within Each Course Category](figures/fig8_gender_category_split.png)

### 4.3 Course Category Popularity & Demand Index

Because every category contains exactly **5 courses**, raw enrollment counts align directly with normalized demand (`PopularityIndex`, where `100.0` equals the catalog mean of 166.7 enrollments/course):

| Rank | Category | Courses | Enrollments | Share | Avg / Course | Popularity Index |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Data Science | 5 | 916 | 9.16% | 183.2 | **109.9** |
| 2 | Finance | 5 | 864 | 8.64% | 172.8 | **103.7** |
| 3 | Web Development | 5 | 844 | 8.44% | 168.8 | **101.3** |
| 4 | Business | 5 | 833 | 8.33% | 166.6 | 100.0 |
| 5 | Project Management | 5 | 829 | 8.29% | 165.8 | 99.5 |
| 5 | Artificial Intelligence | 5 | 829 | 8.29% | 165.8 | 99.5 |
| 7 | Design | 5 | 827 | 8.27% | 165.4 | 99.2 |
| 8 | Cybersecurity | 5 | 819 | 8.19% | 163.8 | 98.3 |
| 8 | Machine Learning | 5 | 819 | 8.19% | 163.8 | 98.3 |
| 10 | Digital Marketing | 5 | 808 | 8.08% | 161.6 | 97.0 |
| 11 | Programming | 5 | 806 | 8.06% | 161.2 | 96.7 |
| 11 | Marketing | 5 | 806 | 8.06% | 161.2 | 96.7 |

- **Top 5 Individual Courses:** *Data Analysis with Python* (196, Free/Intermediate), *Social Media Strategy* (194, Free/Beginner), *Statistical Analysis* (192, Paid/Beginner), *AI Ethics* (186, Free/Beginner), *Machine Learning Fundamentals* (185, Free/Intermediate). Notably, **3 of the top 5 courses belong to Data Science**.
- **Bottom 5 Individual Courses:** *AI for Beginners* (140, Paid/Beginner), *SEO for E-commerce* (140, Paid/Advanced), *Google Ads Mastery* (148, Paid/Advanced), *Java Programming* (149, Free/Intermediate), *Data Encryption* (150, Paid/Intermediate). **4 of the bottom 5 courses are Paid.**

![Course Category Popularity & Demand Index](figures/fig3_category_popularity.png)

### 4.4 Course Level & Access Type Mix

| Dimension | Segment | Courses | Enrollments | Share | Avg / Course |
| --- | --- | ---: | ---: | ---: | ---: |
| Level | Beginner | 21 | 3,573 | 35.73% | 170.1 |
| Level | Intermediate | 18 | 2,952 | 29.52% | 164.0 |
| Level | Advanced | 21 | 3,475 | 34.75% | 165.5 |
| Type | Free | 38 | 6,403 | 64.03% | 168.5 |
| Type | Paid | 22 | 3,597 | 35.97% | 163.5 |

Enrollment share across `CourseLevel × CourseType` shows higher Paid share in **Advanced** courses (42.30% Paid vs. 32.97% Beginner and 32.15% Intermediate). Crucially, comparing this against the catalog table (Advanced: 9/21 Paid = 42.86%; Beginner: 7/21 = 33.33%; Intermediate: 6/18 = 33.33%) confirms that this pattern tracks **catalog supply mix** closely.

![Enrollment Mix by Difficulty Level & Access Type](figures/fig4_level_and_type.png)

### 4.5 Demographics × Course Preferences & Hypothesis Tests

| Test Pair | Test | Statistic | df | *p*-value | Cramér's *V* | Significant (*α* = 0.05)? |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| AgeGroup × CourseCategory | χ² | 18.013 | 22 | 0.7052 | 0.0300 | No |
| AgeGroup × CourseLevel | χ² | 3.133 | 4 | 0.5358 | 0.0125 | No |
| AgeGroup × CourseType | χ² | 4.004 | 2 | 0.1350 | 0.0200 | No |
| Gender × CourseCategory | χ² | 8.774 | 11 | 0.6427 | 0.0296 | No |
| Gender × CourseLevel | χ² | 0.198 | 2 | 0.9058 | 0.0044 | No |
| Gender × CourseType | χ² | 0.142 | 1 | 0.7058 | 0.0038 | No |
| **CourseLevel × CourseType** | **χ²** | **93.190** | **2** | **<0.0001** | **0.0965** | **Yes** *(supply mix)* |
| Gender vs. Enrollments/User | Mann–Whitney *U* | 1,148,924.0 | — | 0.2653 | — | No |
| AgeGroup vs. Enrollments/User | Kruskal–Wallis *H* | 1.007 | 2 | 0.6043 | — | No |

![Age Group × Course Category Heatmap](figures/fig5_age_category_heatmap.png)

![Skill-Level Preferences Across Demographic Segments](figures/fig6_level_preferences.png)

### 4.6 Behavioral Insights & Engagement Concentration

- **Mean vs. Median Skew:** Learners enroll in **3.33 courses on average**, yet the **median is only 1.0 course**.
- **Bimodal Engagement Clusters:**
  - **Single-course learners:** **1,620 (54.00%)**
  - **Moderate learners (2–4 courses):** **926 (30.87%)**
  - **Transition gap (5–9 courses):** **1 (0.03%)**
  - **Power learners (10–16 courses):** **453 (15.10%)**
- **Pareto Concentration:** Gini coefficient = **0.546**. The **top 10% of learners (300 users)** drive **42.34% of all enrollments**, and the **top 20% generate 66.52%**.
- **Monthly Stability:** Enrollments remain relatively steady throughout 2025, ranging from **762** (October 2025) to **899** (June 2025).

![Learner Engagement Distribution & Monthly Trend](figures/fig7_behavior_and_trend.png)

---

## 5. Strategic Recommendations

1. **Close the 36+ Age Gap:** Launch targeted mid-career upskilling and digital-literacy outreach campaigns partnered with community centers and public institutions to reach `36–45` and `45+` residents currently unrepresented (0%) on EduPro.
2. **Convert Single-Course Learners into Multi-Course Journeys:** Because 54.0% of learners stop after one course—and an extreme gap exists between 2–4 courses and 10+ courses—introduce guided 3-course learning pathways (Beginner → Intermediate → Advanced) with automated next-course nudges.
3. **Prioritize High-Demand Curriculum Expansion:** Expand Data Science (Index `109.9`) and Finance (Index `103.7`) offerings first, while refreshing positioning and sample previews for low-enrollment Paid courses in Digital Marketing (*SEO for E-commerce*, *Google Ads Mastery*).
4. **Fix Catalog Metadata Anomalies:** Correct the three mismatched `CourseLevel` tags (`CR00004`, `CR00006`, `CR00053`) to maintain trust in level-based filtering.
5. **Avoid Demographic Stereotyping in Course Recommendations:** Because preferences do not differ meaningfully by gender or age inside 15–35, recommend courses based on **prior enrollments and skill progression** rather than demographic assumptions.

---

## 6. Limitations

- **Age Coverage Ceiling:** Dataset contains no learners older than 35; findings cannot generalize to mid-career or senior cohorts without new enrollment data.
- **No Completion or Outcome Data:** Only enrollment transactions are captured; course completion rates, quiz scores, and learner satisfaction surveys are absent.
- **Synthetic Regularity:** Uniform category counts (5 per category), zero repeat pairs, and near-uniform cross-tabulations suggest synthetic/simulated data characteristics; findings should be validated on live production telemetry as EduPro scales.

---

## 7. Conclusion

EduPro demonstrates strong foundational health in **data integrity**, **gender equity**, and **steady year-round enrollment volume** across 12 subject domains. The primary strategic levers revealed by descriptive analytics are **expanding demographic reach beyond age 35**, **bridging the sharp divide between single-course samplers (54%) and power learners (15.1%)**, and **aligning catalog supply and metadata quality** with observed demand. The accompanying interactive **Streamlit Dashboard** equips stakeholders to slice these metrics dynamically and translate data directly into inclusive education planning.
