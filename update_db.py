import sqlite3
try:
    conn = sqlite3.connect('portfolio.db')
    conn.execute("ALTER TABLE team_members ADD COLUMN profile_template TEXT DEFAULT 'profile.html'")
    conn.commit()
    print("Boom! Database updated successfully.")
except Exception as e:
    print("Error:", e)