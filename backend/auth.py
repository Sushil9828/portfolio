"""
Authentication: session-based login, password hashing
"""
from functools import wraps
from flask import session, redirect, url_for, request
from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(password):
    """Hash password using Werkzeug (PBKDF2)."""
    return generate_password_hash(password, method='pbkdf2:sha256')


def verify_password(stored, password):
    """Verify password against stored hash."""
    return check_password_hash(stored, password) if stored else False


def login_required(f):
    """Decorator: require admin login."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return {'error': 'Unauthorized'}, 401
            return redirect(url_for('admin_login', next=request.url))
        return f(*args, **kwargs)
    return decorated


def get_db():
    """Get database connection - imported from app context."""
    from flask import g
    import sqlite3
    from config import DATABASE_PATH
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db
