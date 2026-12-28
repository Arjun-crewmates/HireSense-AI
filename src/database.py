"""SQLite persistence layer."""
import csv
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from .skills import canonical, extract_skills

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("RESUME_DB", ROOT / "data" / "resume_analyzer.db"))
SCHEMA_PATH = ROOT / "schema.sql"
JOBS_CSV = ROOT / "data" / "sample_jobs.csv"


@contextmanager
def connect(db_path=None):
    conn = sqlite3.connect(str(db_path or DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path=None):
    with connect(db_path) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        columns = [
            row["name"]
            for row in conn.execute("PRAGMA table_info(job_skills)").fetchall()
        ]

        if "priority" not in columns:
            conn.execute(
                """
                ALTER TABLE job_skills
                ADD COLUMN priority TEXT NOT NULL DEFAULT 'preferred'
                CHECK (priority IN ('must_have', 'preferred'))
                """
            )


def _skill_id(conn, name):
    name = canonical(name)
    conn.execute("INSERT OR IGNORE INTO skills (skill_name) VALUES (?)", (name,))
    return conn.execute("SELECT skill_id FROM skills WHERE skill_name = ?", (name,)).fetchone()[0]


# ---------- jobs ----------

def add_job(title, company, category, description, skills=None, db_path=None,
            must_have_skills=None, preferred_skills=None):
    """Insert a job with separately classified skill priorities."""

    if must_have_skills is None and preferred_skills is None:
        must_have_skills = []
        preferred_skills = skills if skills is not None else extract_skills(description)
    else:
        must_have_skills = must_have_skills or []
        preferred_skills = preferred_skills or []

        classified = {canonical(s) for s in must_have_skills + preferred_skills}
        for skill in (skills or []):
            if canonical(skill) not in classified:
                preferred_skills.append(skill)
                classified.add(canonical(skill))

    must_have = {}
    for skill in must_have_skills:
        name = canonical(skill)
        if name:
            must_have[name] = name

    preferred = {}
    for skill in preferred_skills:
        name = canonical(skill)
        if name and name not in must_have:
            preferred[name] = name

    with connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO jobs (job_title, company, category, description) VALUES (?, ?, ?, ?)",
            (title, company, category, description),
        )
        job_id = cur.lastrowid

        for skill in must_have.values():
            conn.execute(
                "INSERT OR IGNORE INTO job_skills (job_id, skill_id, priority) VALUES (?, ?, 'must_have')",
                (job_id, _skill_id(conn, skill)),
            )

        for skill in preferred.values():
            conn.execute(
                "INSERT OR IGNORE INTO job_skills (job_id, skill_id, priority) VALUES (?, ?, 'preferred')",
                (job_id, _skill_id(conn, skill)),
            )

    return job_id



def seed_jobs_if_empty(db_path=None):
    with connect(db_path) as conn:
        if conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] > 0:
            return 0
    if not JOBS_CSV.exists():
        return 0
    n = 0
    with open(JOBS_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            skills = [s.strip() for s in row["required_skills"].split(";") if s.strip()]
            add_job(row["job_title"], row["company"], row["category"], row["description"], skills, db_path)
            n += 1
    return n



def get_jobs(exclude_category=None, db_path=None):
    """Retrieve jobs with all skills and their separate priorities."""

    where, params = "", ()

    if exclude_category:
        where, params = "WHERE COALESCE(j.category,'') != ?", (exclude_category,)

    q = f"""
        SELECT
            j.job_id,
            j.job_title,
            j.company,
            j.category,
            j.description,
            COALESCE(GROUP_CONCAT(s.skill_name, '||'), '') AS skills,
            COALESCE(
                GROUP_CONCAT(
                    CASE WHEN js.priority = 'must_have'
                    THEN s.skill_name END, '||'
                ), ''
            ) AS must_have_skills,
            COALESCE(
                GROUP_CONCAT(
                    CASE WHEN js.priority = 'preferred'
                    THEN s.skill_name END, '||'
                ), ''
            ) AS preferred_skills
        FROM jobs j
        LEFT JOIN job_skills js ON js.job_id = j.job_id
        LEFT JOIN skills s ON s.skill_id = js.skill_id
        {where}
        GROUP BY j.job_id
        ORDER BY j.job_id
    """

    with connect(db_path) as conn:
        rows = conn.execute(q, params).fetchall()

    return [
        {
            **dict(row),
            "skills": [x for x in row["skills"].split("||") if x],
            "must_have_skills": [
                x for x in row["must_have_skills"].split("||") if x
            ],
            "preferred_skills": [
                x for x in row["preferred_skills"].split("||") if x
            ],
        }
        for row in rows
    ]



def delete_job(job_id, db_path=None):
    with connect(db_path) as conn:
        conn.execute("DELETE FROM jobs WHERE job_id = ?", (job_id,))


# ---------- candidates ----------
def save_candidate(name, email, resume_file, resume_text, skills, db_path=None):
    with connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO candidates (name, email, resume_file, resume_text) VALUES (?,?,?,?)",
            (name, email, resume_file, resume_text),
        )
        cid = cur.lastrowid
        for s in skills:
            conn.execute("INSERT OR IGNORE INTO candidate_skills VALUES (?,?)", (cid, _skill_id(conn, s)))
    return cid


def save_matches(candidate_id, results, db_path=None):
    with connect(db_path) as conn:
        conn.executemany(
            """INSERT INTO job_matches
               (candidate_id, job_id, match_percentage, skill_score, text_score, matched_skills, missing_skills)
               VALUES (?,?,?,?,?,?,?)""",
            [
                (candidate_id, r["job_id"], r["match_percentage"], r["skill_score"], r["text_score"],
                 ", ".join(r["matched_skills"]), ", ".join(r["missing_skills"]))
                for r in results
            ],
        )


def get_candidates(db_path=None):
    with connect(db_path) as conn:
        return [dict(r) for r in conn.execute(
            """SELECT c.candidate_id, c.name, c.email, c.resume_file, c.created_at,
                      COUNT(cs.skill_id) AS skill_count
               FROM candidates c LEFT JOIN candidate_skills cs ON cs.candidate_id = c.candidate_id
               GROUP BY c.candidate_id ORDER BY c.candidate_id DESC""")]


def get_history(candidate_id=None, db_path=None):
    where, params = "", ()
    if candidate_id:
        where, params = "WHERE m.candidate_id = ?", (candidate_id,)
    q = f"""SELECT m.match_id, m.candidate_id, c.name AS candidate, j.job_title, j.company, j.category,
                   m.match_percentage, m.skill_score, m.text_score, m.matched_skills, m.missing_skills,
                   m.matched_at
            FROM job_matches m
            JOIN candidates c ON c.candidate_id = m.candidate_id
            JOIN jobs j ON j.job_id = m.job_id
            {where} ORDER BY m.matched_at DESC, m.match_percentage DESC"""
    with connect(db_path) as conn:
        return [dict(r) for r in conn.execute(q, params).fetchall()]


def update_job_skills(job_id, must_have_skills, preferred_skills, db_path=None):
    """Update skill priorities for an existing job."""

    must_have = {}
    for skill in must_have_skills:
        name = canonical(skill)
        if name:
            must_have[name] = name

    preferred = {}
    for skill in preferred_skills:
        name = canonical(skill)
        if name and name not in must_have:
            preferred[name] = name

    with connect(db_path) as conn:
        conn.execute(
            "DELETE FROM job_skills WHERE job_id = ?",
            (job_id,)
        )

        for skill in must_have.values():
            conn.execute(
                """INSERT INTO job_skills (job_id, skill_id, priority)
                   VALUES (?, ?, 'must_have')""",
                (job_id, _skill_id(conn, skill))
            )

        for skill in preferred.values():
            conn.execute(
                """INSERT INTO job_skills (job_id, skill_id, priority)
                   VALUES (?, ?, 'preferred')""",
                (job_id, _skill_id(conn, skill))
            )



def delete_candidate(candidate_id, db_path=None):
    with connect(db_path) as conn:
        conn.execute("DELETE FROM candidates WHERE candidate_id = ?", (candidate_id,))
