<<<<<<< HEAD
# Team Portfolio Website

A dynamic, fully customizable Team Portfolio with a no-code Admin Dashboard.

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript (vanilla)
- **Backend:** Python (Flask)
- **Database:** SQLite

## Features

### Public Portfolio
- **Team Section:** Scalable member profiles (Name, Title, Photo, Achievements, Projects, Links)
- **Project Tag Filter:** Filter by C++, Python, Web Dev, ML, etc.
- **Member URLs:** `/profile/username` for each member
- **Events Gallery:** Photos and videos from hackathons, workshops, team events
- **Timeline:** Visual journey (Team Formed → Won Hackathon → Workshop, etc.)
- **Contact Form:** "Hire Our Team" form → emails admin

### Admin Dashboard (No-Code)
- **Login:** Secure session-based auth
- **Members:** Add, edit, remove; upload photos; manage projects/achievements
- **Gallery:** Upload photos/videos for events
- **Timeline:** Add/edit milestones
- **Settings:** Customize colors, hero text, font

### Security
- Parameterized SQL (injection-safe)
- Password hashing (PBKDF2)
- Input sanitization
- File upload restrictions

## Setup

```bash
# Create virtual environment (optional)
python -m venv venv
venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Initialize database & create admin
python database/init_db.py
python database/init_db.py --create-admin admin yourpassword

# Run
python app.py
```

Visit http://localhost:5000

- **Public site:** /
- **Admin:** /admin (login: admin / admin123 by default — **change password!**)

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Flask secret (required in production) |
| `ADMIN_EMAIL` | Email for contact form notifications |
| `MAIL_ENABLED` | Set `true` to enable email |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` | SMTP config for contact form |

## Project Structure

```
portfolio/
├── app.py              # Flask app
├── config.py           # Config
├── backend/             # Auth, models, security
├── database/           # Schema, init
├── static/             # CSS, JS, uploads
└── templates/          # HTML
```

## Adding Team Members via Admin

1. Go to /admin → Members → Add Member
2. Fill slug (URL: /profile/slug), name, title
3. Upload photo, add achievements (one per line)
4. Add projects with name, link, tags (e.g. C++, Python)
5. Save
=======
# portfolio
>>>>>>> 72b8acffb978036e997da4cbdf5e1c886a00241f
