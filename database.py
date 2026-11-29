
import os
import sqlite3
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "queue.db")
CSV_PATH = os.path.join(DATA_DIR, "campus_queue_dataset.csv")

DEFAULT_DEPARTMENTS = [
    "Examination Office",
    "Accounts Office",
    "Administration Office",
    "Library Helpdesk",
    "IT Support"
]

SERVICES = {
    "Examination Office": [
        "Exam Registration",
        "Hall Ticket",
        "Results Enquiry"
    ],
    "Accounts Office": [
        "Fee Payment",
        "Fee Receipt",
        "Scholarship Enquiry"
    ],
    "Administration Office": [
        "Bonafide Certificate",
        "ID Card",
        "General Enquiry"
    ],
    "Library Helpdesk": [
        "Book Issue",
        "Book Return",
        "Library Account"
    ],
    "IT Support": [
        "Wi-Fi Support",
        "Portal Support",
        "Technical Help"
    ]
}


def get_connection():
    return sqlite3.connect(DB_PATH, timeout=20)


def initialize_database():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT UNIQUE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS counters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department TEXT,
            counter_name TEXT,
            active INTEGER DEFAULT 1
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_no TEXT,
            student_name TEXT,
            register_no TEXT,
            department TEXT,
            service TEXT,
            created_at TEXT,
            status TEXT DEFAULT 'Waiting'
        )
    """)

    for department in DEFAULT_DEPARTMENTS:
        cur.execute(
            "INSERT OR IGNORE INTO departments (department_name) VALUES (?)",
            (department,)
        )

    for department in DEFAULT_DEPARTMENTS:
        cur.execute(
            "SELECT COUNT(*) FROM counters WHERE department = ?",
            (department,)
        )

        if cur.fetchone()[0] == 0:
            cur.execute(
                """
                INSERT INTO counters (department, counter_name, active)
                VALUES (?, ?, 1)
                """,
                (department, "Counter 1")
            )

    conn.commit()
    conn.close()


def get_departments():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT department_name FROM departments ORDER BY department_name"
    )

    departments = [row[0] for row in cur.fetchall()]
    conn.close()

    return departments


def get_tokens(department=None, token_date=None):
    conn = get_connection()

    query = "SELECT * FROM tokens WHERE 1=1"
    params = []

    if department and department != "All Departments":
        query += " AND department = ?"
        params.append(department)

    if token_date:
        query += " AND DATE(created_at) = ?"
        params.append(str(token_date))

    query += " ORDER BY id"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    return df


def get_active_counters(department):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT COUNT(*) FROM counters
        WHERE department = ? AND active = 1
        """,
        (department,)
    )

    count = cur.fetchone()[0]
    conn.close()

    return count


def get_all_counters():
    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM counters ORDER BY department, id",
        conn
    )

    conn.close()
    return df


def generate_token_number(department):
    conn = get_connection()
    cur = conn.cursor()

    today = date.today().isoformat()

    cur.execute(
        """
        SELECT COUNT(*) FROM tokens
        WHERE department = ? AND DATE(created_at) = ?
        """,
        (department, today)
    )

    number = cur.fetchone()[0] + 1

    prefix = "".join(
        word[0] for word in department.split()
    ).upper()

    token_number = f"{prefix}-{number:03d}"

    conn.close()
    return token_number


def create_token(student_name, register_no, department, service):
    conn = get_connection()
    cur = conn.cursor()

    today = date.today().isoformat()

    cur.execute(
        """
        SELECT COUNT(*) FROM tokens
        WHERE department = ? AND DATE(created_at) = ?
        """,
        (department, today)
    )

    number = cur.fetchone()[0] + 1

    prefix = "".join(
        word[0] for word in department.split()
    ).upper()

    token_number = f"{prefix}-{number:03d}"

    cur.execute(
        """
        INSERT INTO tokens
        (
            token_no, student_name, register_no,
            department, service, created_at, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            token_number,
            student_name.strip(),
            register_no.strip(),
            department,
            service,
            datetime.now().isoformat(timespec="seconds"),
            "Waiting"
        )
    )

    conn.commit()
    conn.close()

    return token_number


def update_token_status(token_id, new_status):
    valid_statuses = [
        "Waiting",
        "Serving",
        "Completed",
        "Cancelled"
    ]

    if new_status not in valid_statuses:
        raise ValueError("Invalid token status.")

    conn = get_connection()

    conn.execute(
        "UPDATE tokens SET status = ? WHERE id = ?",
        (new_status, int(token_id))
    )

    conn.commit()
    conn.close()


def get_token_by_number(token_number):
    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM tokens WHERE token_no = ?",
        conn,
        params=(token_number.strip().upper(),)
    )

    conn.close()
    return df


def get_average_service_time(department):
    create_historical_dataset()

    history = pd.read_csv(CSV_PATH)

    data = history[
        history["department"] == department
    ]

    if data.empty:
        return 8.0

    return float(data["service_duration"].mean())


def create_historical_dataset():
    if os.path.exists(CSV_PATH):
        return

    np.random.seed(42)
    records = []

    for i in range(1000):
        department = np.random.choice(DEFAULT_DEPARTMENTS)

        arrival = datetime.now() - timedelta(
            days=int(np.random.randint(1, 90)),
            hours=int(np.random.randint(8, 17)),
            minutes=int(np.random.randint(0, 60))
        )

        waiting_time = int(np.random.randint(2, 45))
        service_duration = int(np.random.randint(3, 16))

        service_start = arrival + timedelta(
            minutes=waiting_time
        )

        service_end = service_start + timedelta(
            minutes=service_duration
        )

        records.append({
            "token_id": f"H{i + 1:04d}",
            "student_id": f"STU{np.random.randint(1000, 9999)}",
            "department": department,
            "service_type": np.random.choice(
                SERVICES[department]
            ),
            "arrival_time": arrival,
            "service_start_time": service_start,
            "service_end_time": service_end,
            "waiting_time": waiting_time,
            "service_duration": service_duration,
            "status": "Completed",
            "service_date": arrival.date()
        })

    pd.DataFrame(records).to_csv(
        CSV_PATH,
        index=False
    )


def get_historical_data():
    create_historical_dataset()
    return pd.read_csv(CSV_PATH)


def get_admin_password():
    password = os.getenv("ADMIN_PASSWORD", "demo123")

    try:
        password = st.secrets["ADMIN_PASSWORD"]
    except Exception:
        pass

    return password


# Initialize database and dataset when this module is imported.
initialize_database()
create_historical_dataset()
