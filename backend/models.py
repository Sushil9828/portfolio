"""
Database models - ALL queries use parameterized statements (SQL injection safe)
"""
import sqlite3
import json
from contextlib import contextmanager
from config import DATABASE_PATH


@contextmanager
def get_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def dict_from_row(row):
    """Convert sqlite3.Row to dict."""
    return dict(row) if row else None


# --- Team Members ---
def get_all_members(active_only=True):
    """Get all team members ordered by display_order."""
    with get_connection() as conn:
        if active_only:
            cur = conn.execute(
                "SELECT * FROM team_members WHERE is_active = 1 ORDER BY display_order, id"
            )
        else:
            cur = conn.execute(
                "SELECT * FROM team_members ORDER BY display_order, id"
            )
        rows = cur.fetchall()
    return [dict_from_row(r) for r in rows]


def get_member_by_slug(slug):
    """Get single member by URL slug."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT * FROM team_members WHERE slug = ? AND is_active = 1",
            (slug,)
        )
        return dict_from_row(cur.fetchone())


def get_member_by_id(member_id):
    """Get member by ID (for admin)."""
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM team_members WHERE id = ?", (member_id,))
        return dict_from_row(cur.fetchone())


def create_member(data):
    """Create new team member - parameterized."""
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO team_members 
            (slug, name, title, photo_path, bio, achievements, projects, social_links, display_order, profile_template)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                data.get('slug', ''), data.get('name', ''), data.get('title', ''),
                data.get('photo_path', ''), data.get('bio', ''),
                json.dumps(data.get('achievements', [])),
                json.dumps(data.get('projects', [])),
                json.dumps(data.get('social_links', {})),
                data.get('display_order', 0),
                data.get('profile_template', 'profile.html') # NAYA CODE
            )
        )
        return cur.lastrowid

def update_member(member_id, data):
    """Update team member - parameterized."""
    with get_connection() as conn:
        conn.execute(
            """UPDATE team_members SET
            slug = ?, name = ?, title = ?, photo_path = ?, bio = ?,
            achievements = ?, projects = ?, social_links = ?, display_order = ?, profile_template = ?,
            updated_at = CURRENT_TIMESTAMP
            WHERE id = ?""",
            (
                data.get('slug', ''), data.get('name', ''), data.get('title', ''),
                data.get('photo_path', ''), data.get('bio', ''),
                json.dumps(data.get('achievements', [])),
                json.dumps(data.get('projects', [])),
                json.dumps(data.get('social_links', {})),
                data.get('display_order', 0),
                data.get('profile_template', 'profile.html'), # NAYA CODE
                member_id
            )
        )

def delete_member(member_id):
    """Soft delete - set is_active = 0."""
    with get_connection() as conn:
        conn.execute("UPDATE team_members SET is_active = 0 WHERE id = ?", (member_id,))


def reorder_members(order_list):
    """Update display_order for multiple members."""
    with get_connection() as conn:
        for i, mid in enumerate(order_list):
            conn.execute("UPDATE team_members SET display_order = ? WHERE id = ?", (i, mid))


# --- Gallery ---
def get_all_gallery_items():
    """Get all gallery items."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT * FROM gallery_items ORDER BY display_order, created_at DESC"
        )
        return [dict_from_row(r) for r in cur.fetchall()]


def create_gallery_item(data):
    """Create gallery item."""
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO gallery_items 
            (media_type, file_path, thumbnail_path, title, description, event_date, event_type, layout_template, display_order)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                data.get('media_type', 'photo'),
                data.get('file_path', ''),
                data.get('thumbnail_path', ''),
                data.get('title', ''),
                data.get('description', ''),
                data.get('event_date', ''),
                data.get('event_type', ''),
                data.get('layout_template', 'layout_default'),
                data.get('display_order', 0)
            )
        )
        return cur.lastrowid


def delete_gallery_item(item_id):
    """Delete gallery item."""
    with get_connection() as conn:
        conn.execute("DELETE FROM gallery_items WHERE id = ?", (item_id,))


# --- Milestones ---
def get_all_milestones():
    """Get all timeline milestones."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT * FROM milestones ORDER BY milestone_date ASC, display_order"
        )
        return [dict_from_row(r) for r in cur.fetchall()]


def create_milestone(data):
    """Create milestone."""
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO milestones (title, description, milestone_date, icon, layout_template, display_order)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                data.get('title', ''),
                data.get('description', ''),
                data.get('milestone_date', ''),
                data.get('icon', ''),
                data.get('layout_template', 'layout_default'),
                data.get('display_order', 0)
            )
        )
        return cur.lastrowid


def update_milestone(mid, data):
    """Update milestone."""
    with get_connection() as conn:
        conn.execute(
            """UPDATE milestones SET title = ?, description = ?, milestone_date = ?, icon = ?, layout_template = ?, display_order = ?
            WHERE id = ?""",
            (data.get('title'), data.get('description'), data.get('milestone_date'),
             data.get('icon'), data.get('layout_template', 'layout_default'),
             data.get('display_order'), mid)
        )


def delete_milestone(mid):
    """Delete milestone."""
    with get_connection() as conn:
        conn.execute("DELETE FROM milestones WHERE id = ?", (mid,))


# --- Site Settings ---
def get_setting(key, default=None):
    """Get site setting by key."""
    with get_connection() as conn:
        cur = conn.execute("SELECT value FROM site_settings WHERE key = ?", (key,))
        row = cur.fetchone()
        return row['value'] if row else default


def set_setting(key, value):
    """Set site setting."""
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO site_settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (key, str(value))
        )


def get_all_settings():
    """Get all settings as dict."""
    with get_connection() as conn:
        cur = conn.execute("SELECT key, value FROM site_settings")
        return {r['key']: r['value'] for r in cur.fetchall()}


# --- Admin ---
def get_admin_by_username(username):
    """Get admin by username for login."""
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM admins WHERE username = ?", (username,))
        return dict_from_row(cur.fetchone())


# --- Contact ---
def save_contact_submission(data):
    """Save contact form submission."""
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO contact_submissions (name, email, company, message)
            VALUES (?, ?, ?, ?)""",
            (data['name'], data['email'], data.get('company', ''), data['message'])
        )
        return cur.lastrowid
