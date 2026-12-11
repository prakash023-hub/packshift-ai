
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


DB_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "packshift_history.db"
)


def get_connection():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return sqlite3.connect(DB_PATH)


def initialize_db():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS reports (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                supplier_id TEXT NOT NULL,

                product_id TEXT NOT NULL,

                created_at TEXT NOT NULL,

                affected_orders INTEGER NOT NULL,

                total_shortage INTEGER NOT NULL,

                report_json TEXT NOT NULL
            )
        """)


def save_report(report: dict) -> int:

    summary = report["executive_report"][
        "executive_summary"
    ]

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO reports (
                supplier_id,
                product_id,
                created_at,
                affected_orders,
                total_shortage,
                report_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                summary["supplier_id"],
                summary["product_id"],
                created_at,
                summary["affected_orders"],
                summary["total_shortage"],
                json.dumps(report)
            )
        )

        return cursor.lastrowid


def list_reports(limit: int = 50):

    with get_connection() as connection:

        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT
                id,
                supplier_id,
                product_id,
                created_at,
                affected_orders,
                total_shortage
            FROM reports
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_report(report_id: int):

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT report_json
            FROM reports
            WHERE id = ?
            """,
            (report_id,)
        ).fetchone()

        if row is None:
            return None

        return json.loads(row[0])


if __name__ == "__main__":

    initialize_db()

    print("PackShift history database initialized.")
    print(f"Database location: {DB_PATH}")
