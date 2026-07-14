from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "jobpilot.db"

app = FastAPI(title="JobPilot MVP")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def db_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with closing(db_connection()) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                category TEXT,
                resume_used TEXT,
                salary_target TEXT,
                date_applied TEXT,
                source TEXT,
                recruiter TEXT,
                status TEXT NOT NULL DEFAULT 'Interested',
                follow_up_date TEXT,
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                category TEXT,
                employee_range TEXT,
                remote_friendly TEXT,
                careers_url TEXT,
                priority TEXT,
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.commit()


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    with closing(db_connection()) as conn:
        totals = {
            "applications": conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0],
            "interviews": conn.execute(
                "SELECT COUNT(*) FROM applications WHERE status IN ('Phone Screen','Interview','Final Interview')"
            ).fetchone()[0],
            "offers": conn.execute(
                "SELECT COUNT(*) FROM applications WHERE status='Offer'"
            ).fetchone()[0],
            "followups": conn.execute(
                "SELECT COUNT(*) FROM applications WHERE follow_up_date IS NOT NULL AND follow_up_date <= ? AND status NOT IN ('Rejected','Withdrawn','Offer')",
                (date.today().isoformat(),),
            ).fetchone()[0],
        }
        recent = conn.execute(
            "SELECT * FROM applications ORDER BY created_at DESC LIMIT 8"
        ).fetchall()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"totals": totals, "recent": recent},
    )


@app.get("/applications", response_class=HTMLResponse)
def applications_page(request: Request):
    with closing(db_connection()) as conn:
        rows = conn.execute(
            "SELECT * FROM applications ORDER BY created_at DESC"
        ).fetchall()
    return templates.TemplateResponse(
        request=request,
        name="applications.html",
        context={"applications": rows},
    )


@app.post("/applications")
def add_application(
    company: str = Form(...),
    role: str = Form(...),
    category: str = Form(""),
    resume_used: str = Form(""),
    salary_target: str = Form(""),
    date_applied: str = Form(""),
    source: str = Form(""),
    recruiter: str = Form(""),
    status: str = Form("Interested"),
    follow_up_date: str = Form(""),
    notes: str = Form(""),
):
    with closing(db_connection()) as conn:
        conn.execute(
            """
            INSERT INTO applications
            (company, role, category, resume_used, salary_target, date_applied,
             source, recruiter, status, follow_up_date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                company.strip(), role.strip(), category.strip(), resume_used.strip(),
                salary_target.strip(), date_applied or None, source.strip(),
                recruiter.strip(), status.strip(), follow_up_date or None, notes.strip(),
            ),
        )
        conn.commit()
    return RedirectResponse("/applications", status_code=303)


@app.post("/applications/{application_id}/status")
def update_status(application_id: int, status: str = Form(...)):
    with closing(db_connection()) as conn:
        conn.execute(
            "UPDATE applications SET status=? WHERE id=?",
            (status, application_id),
        )
        conn.commit()
    return RedirectResponse("/applications", status_code=303)


@app.post("/applications/{application_id}/delete")
def delete_application(application_id: int):
    with closing(db_connection()) as conn:
        conn.execute("DELETE FROM applications WHERE id=?", (application_id,))
        conn.commit()
    return RedirectResponse("/applications", status_code=303)


@app.get("/companies", response_class=HTMLResponse)
def companies_page(request: Request):
    with closing(db_connection()) as conn:
        rows = conn.execute(
            "SELECT * FROM companies ORDER BY priority DESC, name"
        ).fetchall()
    return templates.TemplateResponse(
        request=request,
        name="companies.html",
        context={"companies": rows},
    )


@app.post("/companies")
def add_company(
    name: str = Form(...),
    category: str = Form(""),
    employee_range: str = Form(""),
    remote_friendly: str = Form("Unknown"),
    careers_url: str = Form(""),
    priority: str = Form("Medium"),
    notes: str = Form(""),
):
    with closing(db_connection()) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO companies
            (name, category, employee_range, remote_friendly, careers_url, priority, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name.strip(), category.strip(), employee_range.strip(),
                remote_friendly.strip(), careers_url.strip(), priority.strip(), notes.strip(),
            ),
        )
        conn.commit()
    return RedirectResponse("/companies", status_code=303)


@app.post("/companies/{company_id}/delete")
def delete_company(company_id: int):
    with closing(db_connection()) as conn:
        conn.execute("DELETE FROM companies WHERE id=?", (company_id,))
        conn.commit()
    return RedirectResponse("/companies", status_code=303)
