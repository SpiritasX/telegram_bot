from pathlib import Path
from app.database.connection import get_connection

def init_db():
    conn = get_connection()

    schema_path = Path(__file__).parent / "schema.sql"

    with open(schema_path, "r") as f:
        conn.executescript(f.read())

    # Migrations for existing topics table
    cursor = conn.execute("PRAGMA table_info(topics)")
    columns = [row["name"] for row in cursor.fetchall()]

    if "description" not in columns:
        conn.execute("ALTER TABLE topics ADD COLUMN description TEXT")
    
    if "last_updated_at" not in columns:
        conn.execute("ALTER TABLE topics ADD COLUMN last_updated_at TEXT")
        # Initialize last_updated_at with created_at for existing records
        conn.execute("UPDATE topics SET last_updated_at = created_at WHERE last_updated_at IS NULL")

    # Migrations for users table
    cursor = conn.execute("PRAGMA table_info(users)")
    user_columns = [row["name"] for row in cursor.fetchall()]

    if "student_id" not in user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN student_id TEXT")
    
    if "added_by" not in user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN added_by INTEGER")

    conn.commit()
    conn.close()
