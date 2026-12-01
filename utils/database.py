
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "global_minds.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mobile TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mobile TEXT NOT NULL,
                amount INTEGER NOT NULL DEFAULT 50,
                utr TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                submitted_at TEXT NOT NULL,
                reviewed_at TEXT,
                reviewed_by TEXT,
                FOREIGN KEY (mobile) REFERENCES students(mobile)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_payments_mobile_status
            ON payments(mobile, status)
        """)


def register_student(mobile):
    mobile = str(mobile).strip()
    if not mobile.isdigit() or len(mobile) != 10:
        raise ValueError("Valid 10-digit mobile number required.")

    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO students (mobile, created_at)
            VALUES (?, ?)
            """,
            (mobile, datetime.now(timezone.utc).isoformat())
        )


def submit_payment(mobile, utr):
    mobile = str(mobile).strip()
    utr = str(utr).strip().upper()

    if not mobile.isdigit() or len(mobile) != 10:
        raise ValueError("Valid 10-digit mobile number required.")

    if len(utr) < 8 or len(utr) > 30:
        raise ValueError("Please enter a valid UTR/reference number.")

    register_student(mobile)

    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM payments WHERE utr = ?",
            (utr,)
        ).fetchone()

        if existing:
            raise ValueError("This UTR has already been submitted.")

        conn.execute(
            """
            INSERT INTO payments
            (mobile, amount, utr, status, submitted_at)
            VALUES (?, 50, ?, 'pending', ?)
            """,
            (mobile, utr, datetime.now(timezone.utc).isoformat())
        )


def has_approved_payment(mobile):
    mobile = str(mobile).strip()

    with get_connection() as conn:
        result = conn.execute(
            """
            SELECT id FROM payments
            WHERE mobile = ? AND status = 'approved'
            LIMIT 1
            """,
            (mobile,)
        ).fetchone()

    return result is not None


def get_pending_payments():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, mobile, amount, utr, submitted_at
            FROM payments
            WHERE status = 'pending'
            ORDER BY id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def review_payment(payment_id, approve, reviewer="Author"):
    status = "approved" if approve else "rejected"

    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE payments
            SET status = ?, reviewed_at = ?, reviewed_by = ?
            WHERE id = ? AND status = 'pending'
            """,
            (
                status,
                datetime.now(timezone.utc).isoformat(),
                reviewer,
                int(payment_id)
            )
        )

    return cursor.rowcount == 1


# Create database tables when this module is imported.
init_db()
