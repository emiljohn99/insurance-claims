import sqlite3
from pathlib import Path
from contextlib import closing


DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "policy_registry.db"
)


def initialize_database():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS issued_policies (
                policy_number TEXT PRIMARY KEY,
                insurer TEXT NOT NULL,
                product_uin TEXT NOT NULL,
                document_id TEXT NOT NULL
            )
        """)

        conn.commit()

def find_policy(policy_number):

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.row_factory = sqlite3.Row

        result = conn.execute(
            """
            SELECT *
            FROM issued_policies
            WHERE policy_number = ?
            """,
            (policy_number,)
        ).fetchone()

        if result is None:
            return None

        return dict(result)