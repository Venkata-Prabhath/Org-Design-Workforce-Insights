# Org Design & Workforce Insights Dashboard

Interactive organizational design dashboard built with **Python, Pandas, Plotly & Streamlit**. Explores headcount, spans of control, reporting layers, skills coverage, and what-if restructuring scenarios — all using a fully synthetic, seeded employee dataset.

> **All data is fictional** — generated for portfolio demonstration purposes only.

---

## Features

| Tab | What it shows |
|-----|---------------|
| **📊 Overview** | Headcount by department & location, hiring trend, tenure distribution |
| **🧱 Org Structure** | Org pyramid (level mix), reporting depth histogram, span of control by department, manager explorer table |
| **🧠 Skills Coverage** | Heatmap of 48 skills across 10 departments — highlights single points of failure and concentration risk |
| **⚖️ Restructuring Scenarios** | Compare current org against: (A) flatten by removing Team Lead layer, (B) consolidate small departments into Shared Services — live KPI deltas |

---

## Quick Start

```bash
# 1. Clone / copy this folder
cd "Org Design & Workforce Insights"

# 2. Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Install deps
pip install -r requirements.txt

# 4. Generate the dataset (idempotent, seeded, reproducible)
python generate_data.py

# 5. Run the dashboard
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

---

## Project Structure

```
Org Design & Workforce Insights/
├── app.py              # Streamlit dashboard (main entry point)
├── generate_data.py    # Synthetic employee dataset generator (seeded: 42)
├── data/
│   └── employees.csv   # Generated dataset (~460 rows, 11 columns)
├── requirements.txt
└── README.md           # This file
```

---

## Dataset Schema (`employees.csv`)

| Column | Type | Description |
|--------|------|-------------|
| `emp_id` | string | Unique ID (`E1001`, `E1002`…) |
| `name` | string | Fictional full name |
| `department` | string | One of 10 departments (Engineering, Sales, HR, Finance, etc.) |
| `team` | string | Team within department |
| `level` | string | Hierarchical level (CEO → VP → Director → Manager → Team Lead → Senior IC → Mid IC → Junior IC) |
| `manager_id` | string | `emp_id` of direct manager (null for CEO) |
| `hire_date` | date | Hire date (2012–2025) |
| `location` | string | Bengaluru, Chennai, Hyderabad, Pune, Remote - India, Remote - US |
| `salary_k` | float | Annual salary in $k (band midpoint ±10%) |
| `status` | string | `Active` or `Ex-Employee` |
| `skills` | string | Comma-separated list of 3 skills per employee |

**Counts**: ~460 total / ~442 active employees across 10 departments, 5 reporting layers, 48 distinct skills.

---

## Tech Stack

- **Python 3.10+**
- **Pandas** – data wrangling, pivot tables, hierarchy walks
- **Plotly Express / Graph Objects** – interactive charts (bar, pie, line, histogram, heatmap)
- **Streamlit** – web app framework (sidebar filters, tabs, metrics, tables)
- **NumPy** – random generation (seeded for reproducibility)

---

## Screenshots

*(Add screenshots after running locally — Streamlit has a built-in "Download" button in the chart toolbar, or use the 📷 icon in the Streamlit menu.)*

---

## Deploy to Streamlit Community Cloud (Free)

1. Push this repo to **GitHub** (public or private). Make sure `data/employees.csv` is committed — it is fully synthetic (no PII), so it is safe to publish.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Connect your GitHub account → select this repo → branch `main` → main file `app.py`.
4. Click **Deploy**. It installs `requirements.txt`, then serves `app.py`.
5. Share the public URL on your portfolio / LinkedIn.

> **Self-healing**: if `data/employees.csv` is missing, `app.py` automatically regenerates it by importing `generate_data.py` on first load (seeded, so the data is always identical).

---

## Extending / Customizing

| Want to… | Do this |
|----------|---------|
| Change org size | Edit `DEPARTMENTS` dict in `generate_data.py` (counts per level per dept) |
| Add departments | Add a new entry to `DEPARTMENTS` with `teams`, `skills`, and headcounts |
| Change skills | Replace skill lists per department in `generate_data.py` |
| Add scenario | Add a new branch in the `scenario` radio block in `app.py` (Tab 4) |
| Deploy to cloud | Push to GitHub → connect to **Streamlit Community Cloud** (free) |
| Add authentication | Wrap `app.py` in `streamlit-authenticator` or use Streamlit Cloud's built-in auth |

---

## Portfolio Talking Points

When showing this project in an interview or on LinkedIn, you can highlight:

- **Org design metrics implemented from scratch**: span of control (avg 5.2 → 8.1 when flattened), reporting depth (5 → 4 layers), manager:IC ratio (19%)
- **Hierarchy walk with memoization** — recursive depth calculation on 400+ nodes with zero cycles, O(n) via caching
- **What-if scenario engine** — live recomputation of org structure + KPIs on radio change, no backend needed
- **Skills coverage heatmap** — identifies single points of failure (e.g., only 9 people with "Strategy", 10 with "Compliance")
- **Fully reproducible synthetic data** — seeded generator, no PII, safe to share publicly
- **Clean, portfolio-ready code** — typed functions, docstrings, modular tabs, comment-rich logic

---

## License

MIT — free to use, adapt, and include in your portfolio.

---

## Author

Built by **Prabhath** as part of a data analyst / HR analytics portfolio targeting organizational design roles.
