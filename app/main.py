import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import psycopg
from psycopg.rows import dict_row

app = FastAPI(title="MIREA Debts")

app.mount("/static", StaticFiles(directory="app/static"), name="static")


def get_conn():
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL is not set")
    if "sslmode=" not in db_url:
        sep = "&" if "?" in db_url else "?"
        db_url = f"{db_url}{sep}sslmode=require"
    return psycopg.connect(db_url, row_factory=dict_row, connect_timeout=10)


@app.get("/")
def index():
    return FileResponse("app/static/index.html")


@app.get("/health")
def health():
    try:
        with get_conn() as conn:
            conn.execute("SELECT 1").fetchone()
        return {"status": "ok"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/summary")
def summary():
    sql = """
    SELECT
        sg.code AS group_code,
        s.student_id,
        s.full_name,
        s.is_active,
        COUNT(sa.access_id) AS tracked_courses,
        COUNT(*) FILTER (WHERE sa.debt_status = 'open') AS open_debts,
        COUNT(*) FILTER (WHERE sa.debt_status = 'cleared') AS cleared_debts
    FROM students s
    JOIN study_groups sg ON sg.group_id = s.group_id
    LEFT JOIN student_access sa ON sa.student_id = s.student_id
    GROUP BY sg.code, s.student_id, s.full_name, s.is_active
    ORDER BY open_debts DESC, s.full_name
    """
    with get_conn() as conn:
        rows = conn.execute(sql).fetchall()
    return {"items": rows}


@app.get("/api/debts")
def open_debts():
    sql = """
    SELECT
        s.student_id,
        s.full_name,
        sem.label AS semester_label,
        c.title AS course_title,
        sa.access_status,
        sa.debt_status
    FROM student_access sa
    JOIN students s ON s.student_id = sa.student_id
    JOIN courses c ON c.course_id = sa.course_id
    JOIN semesters sem ON sem.semester_id = c.semester_id
    WHERE sa.debt_status = 'open'
    ORDER BY sem.seq_num, s.full_name, c.title
    """
    with get_conn() as conn:
        rows = conn.execute(sql).fetchall()
    return {"items": rows}
