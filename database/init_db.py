"""
Database initialization - creates tables and default admin
"""
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = BASE_DIR / 'database' / 'schema.sql'
DB_PATH = BASE_DIR / 'portfolio.db'


def init_db():
    """Initialize database from schema and create default admin."""
    conn = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH, 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")


def create_default_admin(username='admin', password='admin123'):
    """Create default admin - CHANGE PASSWORD after first login!"""
    from werkzeug.security import generate_password_hash
    conn = sqlite3.connect(DB_PATH)
    pwd_hash = generate_password_hash(password, method='pbkdf2:sha256')
    try:
        conn.execute(
            "INSERT INTO admins (username, password_hash, email) VALUES (?, ?, ?)",
            (username, pwd_hash, 'admin@example.com')
        )
        conn.commit()
        print(f"Default admin created: {username} / {password}")
    except sqlite3.IntegrityError:
        print("Admin already exists")
    conn.close()


def migrate_db():
    """Apply lightweight migrations (add new columns if missing)."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    def has_column(table, column):
        cur.execute(f"PRAGMA table_info({table})")
        return any(row[1] == column for row in cur.fetchall())

    # team_members.profile_template
    if not has_column('team_members', 'profile_template'):
        cur.execute(
            "ALTER TABLE team_members "
            "ADD COLUMN profile_template TEXT NOT NULL DEFAULT 'template_default'"
        )

    # gallery_items.layout_template
    if not has_column('gallery_items', 'layout_template'):
        cur.execute(
            "ALTER TABLE gallery_items "
            "ADD COLUMN layout_template TEXT NOT NULL DEFAULT 'layout_default'"
        )

    # milestones.layout_template
    if not has_column('milestones', 'layout_template'):
        cur.execute(
            "ALTER TABLE milestones "
            "ADD COLUMN layout_template TEXT NOT NULL DEFAULT 'layout_default'"
        )

    conn.commit()
    conn.close()


if __name__ == '__main__':
    init_db()
    migrate_db()
    if len(sys.argv) > 1 and sys.argv[1] == '--create-admin':
        create_default_admin(
            sys.argv[2] if len(sys.argv) > 2 else 'admin',
            sys.argv[3] if len(sys.argv) > 3 else 'admin123'
        )
