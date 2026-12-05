PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS mirrors(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    base_url TEXT NOT NULL,
    location TEXT,
    protocols TEXT,
    status TEXT DEFAULT 'active',
    updated_at DATETIME DEFAULT (datetime('now', 'localtime'))
);
CREATE TABLE IF NOT EXISTS resources(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    upstream_url TEXT NOT NULL,
    license TEXT,
    description TEXT
);