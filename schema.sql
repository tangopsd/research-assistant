PRAGMA foreign_keys = ON;  -- SQLite ignores foreign keys unless this is on

CREATE TABLE sessions (
    id          INTEGER PRIMARY KEY,
    user_id     TEXT,                       -- empty while single-user
    created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE queries (
    id             INTEGER PRIMARY KEY,
    session_id     INTEGER NOT NULL REFERENCES sessions(id),
    question_text  TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'pending'
                   CHECK (status IN ('pending', 'complete', 'failed')),
    created_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sources (
    id               INTEGER PRIMARY KEY,
    query_id         INTEGER NOT NULL REFERENCES queries(id),
    type             TEXT NOT NULL CHECK (type IN ('paper', 'web')),
    title            TEXT NOT NULL,
    url              TEXT NOT NULL,
    content          TEXT,
    relevance_score  REAL,
    retrieved_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE agent_outputs (
    id           INTEGER PRIMARY KEY,
    query_id     INTEGER NOT NULL REFERENCES queries(id),
    agent_name   TEXT NOT NULL CHECK (agent_name IN ('planner', 'synthesis', 'critic')),
    output_text  TEXT NOT NULL,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE final_answers (
    id           INTEGER PRIMARY KEY,
    query_id     INTEGER NOT NULL UNIQUE REFERENCES queries(id),
    answer_text  TEXT NOT NULL,
    was_revised  INTEGER NOT NULL DEFAULT 0 CHECK (was_revised IN (0, 1)),
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
