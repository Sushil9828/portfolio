# Team Portfolio Website - Project Structure

```
portfolio/
├── app.py                    # Main Flask application entry point
├── config.py                 # Configuration & environment variables
├── requirements.txt          # Python dependencies
├── database/
│   ├── schema.sql            # Database schema (SQLite)
│   └── init_db.py            # Database initialization script
├── backend/
│   ├── __init__.py
│   ├── auth.py               # Authentication & session management
│   ├── models.py             # Database models & queries (SQL injection safe)
│   ├── security.py           # Security utilities (input sanitization, etc.)
│   └── email_service.py      # Contact form email handler
├── static/
│   ├── css/
│   │   ├── main.css          # Public portfolio styles
│   │   ├── admin.css         # Admin dashboard styles
│   │   └── variables.css     # CSS variables for admin customization
│   ├── js/
│   │   ├── main.js           # Public portfolio interactivity
│   │   ├── admin.js          # Admin dashboard logic
│   │   └── api.js            # API client utilities
│   └── uploads/              # User-uploaded media (gitignored)
│       ├── profiles/         # Team member photos
│       ├── gallery/          # Event photos/videos
│       └── thumbnails/       # Generated thumbnails
├── templates/
│   ├── base.html             # Base template
│   ├── index.html            # Public portfolio homepage
│   ├── profile.html          # Individual member profile page
│   ├── admin/
│   │   ├── login.html        # Admin login
│   │   ├── dashboard.html    # Main admin dashboard
│   │   ├── members.html      # Member management
│   │   ├── gallery.html      # Media management
│   │   └── settings.html     # UI customization
└── README.md                 # Setup & deployment instructions
```

## Database: SQLite (recommended for small teams)
- Portable, no separate server needed
- Can migrate to PostgreSQL for production scale

## Security Layers
- Parameterized queries (SQL injection prevention)
- CSRF tokens on all forms
- Session-based auth with secure cookies
- Input sanitization & validation
- File upload restrictions (type, size)
