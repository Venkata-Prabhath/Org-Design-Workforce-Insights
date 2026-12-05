"""
Org Design & Workforce Insights Dashboard
==========================================
Synthetic employee dataset generator.

Generates a realistic, fully fictional employee dataset (~600 employees)
with a proper reporting hierarchy (CEO -> VPs -> Managers -> ICs),
so the dashboard can compute spans of control, reporting layers and
skills coverage.

All data is synthetic - no real people or companies are represented.

Usage:
    python generate_data.py
Outputs:
    data/employees.csv
"""

import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)

OUT_PATH = Path(__file__).parent / "data" / "employees.csv"

# ----------------------------------------------------------------------
# Organization structure definition
# ----------------------------------------------------------------------

DEPARTMENTS = {
    "Engineering": {
        "vp": 1, "director": 2, "manager": 6, "team_lead": 8,
        "senior_ic": 40, "mid_ic": 60, "junior_ic": 30,
        "teams": ["Platform", "Mobile", "Data", "QA", "DevOps", "Integration"],
        "skills": ["Python", "Java", "SQL", "Cloud", "React", "Testing", "CI/CD", "Docker"],
    },
    "Product": {
        "vp": 1, "director": 1, "manager": 3, "team_lead": 4,
        "senior_ic": 8, "mid_ic": 10, "junior_ic": 4,
        "teams": ["Core Product", "Growth", "Platform PM"],
        "skills": ["Roadmapping", "User Research", "Analytics", "A/B Testing", "Agile"],
    },
    "Data & Analytics": {
        "vp": 1, "director": 1, "manager": 2, "team_lead": 3,
        "senior_ic": 8, "mid_ic": 12, "junior_ic": 6,
        "teams": ["Business Intelligence", "Data Engineering", "Data Science"],
        "skills": ["SQL", "Python", "Power BI", "ETL", "Statistics", "ML"],
    },
    "Human Resources": {
        "vp": 1, "director": 1, "manager": 3, "team_lead": 3,
        "senior_ic": 6, "mid_ic": 8, "junior_ic": 4,
        "teams": ["Talent Acquisition", "HR Operations", "L&D"],
        "skills": ["Recruiting", "HRIS", "Employee Relations", "L&D Design", "Compensation"],
    },
    "Finance": {
        "vp": 1, "director": 1, "manager": 3, "team_lead": 2,
        "senior_ic": 6, "mid_ic": 9, "junior_ic": 5,
        "teams": ["Accounting", "FP&A", "Payroll"],
        "skills": ["Financial Reporting", "Budgeting", "SAP", "Compliance", "Audit"],
    },
    "Sales": {
        "vp": 1, "director": 1, "manager": 4, "team_lead": 5,
        "senior_ic": 14, "mid_ic": 20, "junior_ic": 12,
        "teams": ["Enterprise", "Mid-Market", "SMB", "Sales Ops"],
        "skills": ["CRM", "Negotiation", "Lead Generation", "Forecasting", "Account Mgmt"],
    },
    "Marketing": {
        "vp": 1, "director": 1, "manager": 3, "team_lead": 3,
        "senior_ic": 7, "mid_ic": 10, "junior_ic": 6,
        "teams": ["Brand", "Digital", "Content", "Events"],
        "skills": ["SEO", "Content Strategy", "Campaign Mgmt", "Design", "Marketing Analytics"],
    },
    "Customer Support": {
        "vp": 0, "director": 1, "manager": 3, "team_lead": 5,
        "senior_ic": 12, "mid_ic": 25, "junior_ic": 30,
        "teams": ["Tier 1", "Tier 2", "Escalations", "Customer Success"],
        "skills": ["Ticketing", "Product Knowledge", "De-escalation", "Account Mgmt", "QA Review"],
    },
    "Operations": {
        "vp": 1, "director": 1, "manager": 3, "team_lead": 3,
        "senior_ic": 5, "mid_ic": 10, "junior_ic": 8,
        "teams": ["Facilities", "Procurement", "Legal Support"],
        "skills": ["Vendor Mgmt", "Contracts", "Process Improvement", "Logistics", "Safety"],
    },
}

LEVELS = ["CEO", "VP", "Director", "Manager", "Team Lead", "Senior IC", "Mid IC", "Junior IC"]
LAYER_OF = {"CEO": 1, "VP": 2, "Director": 3, "Manager": 4, "Team Lead": 5,
            "Senior IC": 6, "Mid IC": 7, "Junior IC": 8}

FIRST_NAMES = ["Aarav", "Diya", "Rohan", "Ananya", "Vikram", "Meera", "Arjun", "Sneha",
               "Karthik", "Priya", "Rahul", "Divya", "Sanjay", "Kavya", "Nikhil", "Riya",
               "Aditya", "Neha", "Manish", "Pooja", "Suresh", "Lakshmi", "Harish", "Ishita",
               "James", "Sarah", "Michael", "Emma", "David", "Linda", "Daniel", "Sophia",
               "Kevin", "Rachel", "Brian", "Amanda", "Eric", "Nicole", "Peter", "Grace"]
LAST_NAMES = ["Sharma", "Patel", "Reddy", "Iyer", "Nair", "Gupta", "Menon", "Rao",
              "Joshi", "Desai", "Kulkarni", "Bhat", "Fernandes", "D Souza",
              "Smith", "Johnson", "Brown", "Davis", "Miller", "Wilson", "Moore",
              "Taylor", "Anderson", "Thomas", "Jackson", "White", "Harris", "Clark"]

LOCATIONS = ["Bengaluru", "Chennai", "Hyderabad", "Pune", "Remote - India", "Remote - US"]
LOCATION_W = [0.30, 0.15, 0.15, 0.15, 0.15, 0.10]

SALARY_BY_LEVEL = {  # annual, in thousands USD (fictional band midpoints)
    "CEO": 420, "VP": 260, "Director": 175, "Manager": 120,
    "Team Lead": 95, "Senior IC": 88, "Mid IC": 62, "Junior IC": 42,
}


def make_name(used: set) -> str:
    """Create a unique fictional name."""
    for _ in range(100):
        name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        if name not in used:
            used.add(name)
            return name
    n = len(used)
    return f"Employee {n}"


def main() -> None:
    rows = []
    used_names: set = set()
    emp_counter = 1000  # employee IDs start at 1001

    def next_id() -> int:
        nonlocal emp_counter
        emp_counter += 1
        return emp_counter

    # --- CEO ---------------------------------------------------------
    ceo_id = next_id()
    rows.append({
        "emp_id": f"E{ceo_id}",
        "name": make_name(used_names),
        "department": "Executive",
        "team": "Executive",
        "level": "CEO",
        "manager_id": None,
        "hire_date": "2012-04-01",
        "location": rng.choice(LOCATIONS, p=LOCATION_W),
        "salary_k": SALARY_BY_LEVEL["CEO"] * rng.uniform(0.95, 1.05),
        "status": "Active",
        "skills": "Strategy, Leadership",
    })

    for dept, spec in DEPARTMENTS.items():
        vp_id = None
        if spec["vp"]:
            vp_id = next_id()
            rows.append(row_for(vp_id, dept, spec["teams"][0], "VP", None,
                                used_names, years=6 + rng.integers(0, 4)))

        director_ids = []
        for _ in range(spec["director"]):
            d_id = next_id()
            director_ids.append(d_id)
            rows.append(row_for(d_id, dept, rng.choice(spec["teams"]), "Director",
                                vp_id or ceo_id, used_names, years=4 + rng.integers(0, 4)))

        manager_ids = []
        for _ in range(spec["manager"]):
            m_id = next_id()
            manager_ids.append(m_id)
            rows.append(row_for(m_id, dept, rng.choice(spec["teams"]), "Manager",
                                rng.choice(director_ids), used_names, years=3 + rng.integers(0, 4)))

        team_lead_ids = []
        for _ in range(spec["team_lead"]):
            t_id = next_id()
            team_lead_ids.append(t_id)
            rows.append(row_for(t_id, dept, rng.choice(spec["teams"]), "Team Lead",
                                rng.choice(manager_ids), used_names, years=2 + rng.integers(0, 4)))

        for lvl, count in [("Senior IC", spec["senior_ic"]),
                           ("Mid IC", spec["mid_ic"]),
                           ("Junior IC", spec["junior_ic"])]:
            for _ in range(count):
                e_id = next_id()
                rows.append(row_for(
                    e_id, dept, rng.choice(spec["teams"]), lvl,
                    rng.choice(team_lead_ids + manager_ids),
                    used_names,
                    years={"Junior IC": 0, "Mid IC": 1, "Senior IC": 3}[lvl] + int(rng.integers(0, 4)),
                    skills_pool=spec["skills"],
                ))

    df = pd.DataFrame(rows)

    # A few fictional ex-employees so attrition metrics work
    ex_mask = rng.random(len(df)) < 0.04
    ex_mask[df["level"].isin(["CEO", "VP"])] = False
    df.loc[ex_mask, "status"] = "Ex-Employee"

    df = df.sort_values("emp_id").reset_index(drop=True)
    df["salary_k"] = df["salary_k"].round(1)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PATH, index=False)

    active = (df["status"] == "Active").sum()
    print(f"Wrote {len(df)} rows ({active} active) -> {OUT_PATH}")
    print(df["department"].value_counts().to_string())


def row_for(emp_id, dept, team, level, manager_id, used_names, years, skills_pool=None):
    """Build one employee record."""
    if skills_pool is None:
        skills = "Strategy, Leadership" if level in ("CEO", "VP") else ", ".join(
            rng.choice(DEPARTMENTS[dept]["skills"], size=3, replace=False))
    else:
        skills = ", ".join(rng.choice(skills_pool, size=3, replace=False))

    base = SALARY_BY_LEVEL[level]
    salary = base * rng.uniform(0.9, 1.1)
    hire_year = 2026 - years
    hire_date = f"{hire_year}-{rng.integers(1, 13):02d}-{rng.integers(1, 29):02d}"

    return {
        "emp_id": f"E{emp_id}",
        "name": make_name(used_names),
        "department": dept,
        "team": team,
        "level": level,
        "manager_id": f"E{manager_id}" if manager_id else None,
        "hire_date": hire_date,
        "location": rng.choice(LOCATIONS, p=LOCATION_W),
        "salary_k": salary,
        "status": "Active",
        "skills": skills,
    }


if __name__ == "__main__":
    main()
