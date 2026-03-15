"""
Configuration for Team Portfolio Application
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Security
SECRET_KEY = os.environ.get('SECRET_KEY', 'change-this-in-production-use-env-var')
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'

# Database
DATABASE_PATH = BASE_DIR / 'portfolio.db'

# Upload settings
UPLOAD_FOLDER = BASE_DIR / 'static' / 'uploads'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'webm', 'ogg'}

# Email (for contact form)
MAIL_ENABLED = os.environ.get('MAIL_ENABLED', 'false').lower() == 'true'
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@example.com')
# SMTP settings - configure for production
SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_USER = os.environ.get('SMTP_USER', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
