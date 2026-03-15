-- Team Portfolio Database Schema (SQLite)
-- Run via: sqlite3 portfolio.db < database/schema.sql

-- Admin users (Team Leader)
CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    email TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS team_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    title TEXT NOT NULL,
    photo_path TEXT,
    bio TEXT,
    achievements TEXT,           -- JSON array: ["Achievement 1", "Achievement 2"]
    projects TEXT,              -- JSON array: [{"name":"Project","link":"url","tags":["C++","Web"]}]
    social_links TEXT,          -- JSON: {"github":"url","linkedin":"url",...}
    profile_template TEXT NOT NULL DEFAULT 'template_default',
    display_order INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Project tags for filtering (normalized)
CREATE TABLE IF NOT EXISTS project_tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- Gallery items (events, hackathons, workshops)
CREATE TABLE IF NOT EXISTS gallery_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    media_type TEXT NOT NULL,   -- 'photo' or 'video'
    file_path TEXT NOT NULL,
    thumbnail_path TEXT,
    title TEXT,
    description TEXT,
    event_date DATE,
    event_type TEXT,            -- 'hackathon', 'workshop', 'team_event'
    layout_template TEXT NOT NULL DEFAULT 'layout_default',
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Timeline milestones
CREATE TABLE IF NOT EXISTS milestones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    milestone_date DATE NOT NULL,
    icon TEXT,                  -- Optional icon name
    layout_template TEXT NOT NULL DEFAULT 'layout_default',
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Contact form submissions
CREATE TABLE IF NOT EXISTS contact_submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    company TEXT,
    message TEXT NOT NULL,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_read INTEGER DEFAULT 0
);

-- UI customization settings (key-value store)
CREATE TABLE IF NOT EXISTS site_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Default site settings
INSERT OR IGNORE INTO site_settings (key, value) VALUES
    ('primary_color', '#2563eb'),
    ('secondary_color', '#1e40af'),
    ('accent_color', '#f59e0b'),
    ('font_family', 'Inter, system-ui, sans-serif'),
    ('hero_title', 'Our Amazing Team'),
    ('hero_subtitle', 'Building the future, one project at a time'),
    ('section_order', '["team","gallery","timeline","contact"]');

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_members_slug ON team_members(slug);
CREATE INDEX IF NOT EXISTS idx_members_order ON team_members(display_order);
CREATE INDEX IF NOT EXISTS idx_gallery_order ON gallery_items(display_order);
CREATE INDEX IF NOT EXISTS idx_milestones_order ON milestones(display_order);
