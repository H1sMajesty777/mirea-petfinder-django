CREATE TABLE IF NOT EXISTS animal (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    species TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS local_user (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS listing (
    id INTEGER PRIMARY KEY,
    animal_id INTEGER NOT NULL REFERENCES animal(id) ON DELETE RESTRICT,
    author_id INTEGER NOT NULL REFERENCES local_user(id) ON DELETE RESTRICT,
    kind TEXT NOT NULL CHECK (kind IN ('lost', 'found')),
    location TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('open', 'closed'))
);
CREATE TABLE IF NOT EXISTS response (
    id INTEGER PRIMARY KEY,
    listing_id INTEGER NOT NULL REFERENCES listing(id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES local_user(id) ON DELETE RESTRICT,
    message TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS listing_status_kind ON listing(status, kind);
CREATE INDEX IF NOT EXISTS response_listing ON response(listing_id);
