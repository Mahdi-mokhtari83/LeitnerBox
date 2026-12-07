CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL CHECK (length(trim(username)) > 0),
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cards (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    question TEXT NOT NULL CHECK (length(trim(question)) > 0),
    answer TEXT NOT NULL CHECK (length(trim(answer)) > 0),
    slot SMALLINT NOT NULL DEFAULT 1 CHECK (slot BETWEEN 1 AND 6),
    due_at DATE DEFAULT (CURRENT_DATE + 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_reviewed_at DATE,
    CHECK ((slot = 6 AND due_at IS NULL) OR (slot < 6 AND due_at IS NOT NULL))
);

CREATE INDEX IF NOT EXISTS cards_user_slot_due_idx ON cards(user_id, slot, due_at);
