import sqlite3
import hashlib
from pathlib import Path
from contextlib import closing

from services.policy_registry import (
    DB_PATH,
    initialize_database,
    find_policy
)


initialize_database()

pdf_path = Path(
    "C:\\Users\\emilk\\insurance-claims\\backend\\policies\\LIFE INSURANCE CORPORATION OF INDIA.pdf"
)

document_id = hashlib.sha256(
    pdf_path.read_bytes()
).hexdigest()


with closing(sqlite3.connect(DB_PATH)) as conn:

    conn.execute(
        """
        INSERT OR IGNORE INTO issued_policies (
            policy_number,
            insurer,
            product_uin,
            document_id
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            "TEST-LIC-001",
            "LIC",
            "512N338V01",
            document_id
        )
    )

    conn.commit()


print("Policy registry initialized")

print(find_policy("TEST-LIC-001"))