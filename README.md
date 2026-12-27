# Learner Demographics & Course Enrollment Behavior Analysis — EduPro

A complete **descriptive learner intelligence** project built with **Python, pandas, SciPy, Plotly, Seaborn/Matplotlib, and Streamlit** for **EduPro** (Unified Mentor Data Analyst Internship Project | Toronto Government Parks, Forestry & Recreation context).

---

## Key Highlights from the Real Dataset (2025)

- **Scale & Integrity:** `3,000` unique learners · `60` courses (12 categories) · `10,000` enrollments (`2025-01-01` to `2025-12-30`) · **0 nulls, 0 orphan foreign keys, 0 duplicate enrollments**
- **Gender Parity:** Female **50.78%** (5,078) vs. Male **49.22%** (4,922) — **F:M Ratio = 1.032 : 1** (*p* = 0.265, no significant gap)
- **Age Inclusivity Gap:** Observed ages span **15–35 yrs** (mean **24.97**); standard bands **`36–45` and `45+` have 0% representation**
- **Top Category:** **Data Science** (`916` enrollments, `9.16%`, Popularity Index **109.9**)
- **Bimodal Engagement:** **54.0%** take 1 course while **15.1%** take 10–16 courses; Top 10% drive **42.34%** of enrollments (**Gini = 0.546**)
- **Metadata Audit:** Flagged 3 title-vs-level mismatches (`CR00004`, `CR00006`, `CR00053`)

---

## Dashboard Preview & Key Visual

### Live Streamlit Dashboard
![EduPro Streamlit Analytics Dashboard](docs/screenshots/dashboard_overview.png)

### Age Group × Course Category Heatmap
![Age Group vs Course Category Heatmap](docs/figures/fig5_age_category_heatmap.png)

---

## Project Structure

```text
EduPro_Analysis/
├── app.py                        # Interactive 6-tab Streamlit + Plotly dashboard
├── requirements.txt              # Streamlit Cloud & local dependencies
├── pytest.ini
├── .streamlit/config.toml        # Clean teal dashboard theme
├── data/
│   └── EduPro_Dataset.xlsx       # Official dataset (Users, Teachers, Courses, Transactions)
├── src/
│   ├── data_utils.py             # Integration, age segmentation, KPIs, filters
│   └── run_eda.py                # Reproducible EDA, stats tests & 8 PNG figures
├── docs/
│   ├── RESEARCH_PAPER.md         # Complete academic research paper
│   ├── EXECUTIVE_SUMMARY.md      # Stakeholder & government executive summary
│   ├── ER_DIAGRAM.md             # Mermaid ER diagram & data quality audit
│   ├── eda_summary.json          # Exact machine-generated statistical outputs
│   ├── figures/                  # 8 high-resolution EDA charts
│   ├── tables/                   # Aggregated CSV summary tables
│   └── screenshots/              # Live Streamlit app screenshots
└── tests/
    └── test_analysis.py          # Automated pytest suite
```

---

## Quick Start

```powershell
# 1. Create & activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run reproducible EDA & regenerate figures/tables
python -m src.run_eda

# 4. Run automated unit tests
pytest

# 5. Launch interactive Streamlit dashboard
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## Deliverables

- **Research Paper (EDA, insights, statistical tests, recommendations):** [docs/RESEARCH_PAPER.md](docs/RESEARCH_PAPER.md)
- **Executive Summary (government & education stakeholders):** [docs/EXECUTIVE_SUMMARY.md](docs/EXECUTIVE_SUMMARY.md)
- **ER Diagram & Data Integrity Audit:** [docs/ER_DIAGRAM.md](docs/ER_DIAGRAM.md)
- **Automated Test Report (`6 passed`):** [docs/TEST_REPORT.txt](docs/TEST_REPORT.txt)
- **Interactive Dashboard:** `app.py` (Deployable directly to **Streamlit Community Cloud** from GitHub)

---

## Deploying to Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Visit [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Select the repository, branch `main`, and main file path `app.py`.
4. Click **Deploy** — you'll get a public `https://*.streamlit.app` URL ready for Unified Mentor submission.
