CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    telegram_id INTEGER UNIQUE NOT NULL,
    role TEXT NOT NULL,
    username TEXT,
    first_name TEXT,
    last_name TEXT,
    added_at TEXT NOT NULL,
    student_id TEXT UNIQUE,
    added_by INTEGER
);

CREATE TABLE IF NOT EXISTS topics (
    id TEXT PRIMARY KEY,
    title TEXT UNIQUE NOT NULL,
    description TEXT,
    author_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS topic_sources (
    id TEXT PRIMARY KEY,
    topic_id TEXT NOT NULL,
    type TEXT NOT NULL, -- 'url' or 'document'
    content TEXT NOT NULL, -- url or file_id
    name TEXT,
    FOREIGN KEY(topic_id) REFERENCES topics(id)
);

CREATE TABLE IF NOT EXISTS topic_votes (
    topic_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    PRIMARY KEY(topic_id, user_id)
);

CREATE TABLE IF NOT EXISTS registration_codes (
    code TEXT PRIMARY KEY,
    telegram_id INTEGER NOT NULL,
    expires_at TEXT NOT NULL
);