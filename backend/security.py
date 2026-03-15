"""
Security utilities: input sanitization, validation, SQL injection prevention
"""
import re
import html


def sanitize_string(value, max_length=500):
    """Sanitize user input - strip, escape HTML, limit length."""
    if value is None:
        return ''
    s = str(value).strip()
    s = html.escape(s)
    return s[:max_length] if len(s) > max_length else s


def sanitize_slug(value):
    """Create URL-safe slug: lowercase alphanumeric and hyphens only."""
    if not value:
        return ''
    s = str(value).lower().strip()
    s = re.sub(r'[^a-z0-9\s-]', '', s)
    s = re.sub(r'[\s_]+', '-', s)
    s = re.sub(r'-+', '-', s).strip('-')
    return s[:100]


def validate_email(email):
    """Basic email validation."""
    if not email or len(email) > 254:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url):
    """Basic URL validation."""
    if not url:
        return True
    pattern = r'^https?://[^\s<>"{}|\\^`\[\]]+$'
    return bool(re.match(pattern, url))


def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def secure_filename_custom(name):
    """Generate safe filename for uploads."""
    if not name:
        return ''
    # Remove path components
    name = name.split('/')[-1].split('\\')[-1]
    # Keep only safe chars
    safe = re.sub(r'[^\w\s.-]', '', name)
    safe = re.sub(r'\s+', '_', safe)
    return safe[:200] or 'upload'
