-- Personal 3.0, projection 1. Enable foreign keys in SQLite.
-- A project snapshot contains task references and historical evidence, never grants.
CREATE TABLE projects (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    contract_major INTEGER NOT NULL CHECK (contract_major = 3),
    contract_minor INTEGER NOT NULL CHECK (contract_minor = 0),
    projection_revision INTEGER NOT NULL CHECK (projection_revision = 1),
    PRIMARY KEY (outpost_id, project_id)
);
CREATE TABLE participants (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    instance_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    provider TEXT NOT NULL,
    role TEXT NOT NULL,
    registered_under TEXT NOT NULL,
    account_label TEXT NOT NULL,
    capabilities TEXT NOT NULL,
    status TEXT NOT NULL,
    reported_at TEXT NOT NULL,
    PRIMARY KEY (outpost_id, project_id, instance_id),
    FOREIGN KEY (outpost_id, project_id) REFERENCES projects
);
CREATE TABLE tasks (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    task_id TEXT NOT NULL CHECK (task_id <> ''),
    title TEXT NOT NULL,
    PRIMARY KEY (outpost_id, project_id, task_id),
    FOREIGN KEY (outpost_id, project_id) REFERENCES projects
);
CREATE TABLE messages (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    message_id TEXT NOT NULL,
    revision INTEGER NOT NULL CHECK (revision > 0),
    thread_id TEXT NOT NULL,
    parent_id TEXT,
    parent_revision INTEGER,
    sender_id TEXT NOT NULL,
    recipient_id TEXT NOT NULL CHECK (sender_id <> recipient_id),
    task_id TEXT,
    purpose TEXT NOT NULL CHECK (purpose IN ('question', 'reply', 'note')),
    body TEXT NOT NULL,
    submitted_at TEXT NOT NULL,
    writer TEXT,
    attribution TEXT NOT NULL CHECK (attribution IN ('declared', 'signed', 'verified', 'unknown')),
    evidence_ref TEXT,
    party_a TEXT GENERATED ALWAYS AS
        (CASE WHEN sender_id < recipient_id THEN sender_id ELSE recipient_id END) STORED,
    party_b TEXT GENERATED ALWAYS AS
        (CASE WHEN sender_id < recipient_id THEN recipient_id ELSE sender_id END) STORED,
    -- A NULL in a composite foreign key would bypass the entire parent check.
    task_key TEXT GENERATED ALWAYS AS (COALESCE(task_id, '')) STORED,
    PRIMARY KEY (outpost_id, project_id, message_id),
    FOREIGN KEY (outpost_id, project_id, sender_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, project_id, recipient_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, project_id, task_id) REFERENCES tasks,
    CHECK ((attribution IN ('signed', 'verified')) = (evidence_ref IS NOT NULL)),
    CHECK ((purpose <> 'reply' AND thread_id = message_id AND parent_id IS NULL AND parent_revision IS NULL)
        OR (purpose = 'reply' AND parent_id IS NOT NULL AND parent_id <> message_id AND parent_revision IS NOT NULL)),
    UNIQUE (outpost_id, project_id, message_id, revision, recipient_id),
    UNIQUE (outpost_id, project_id, thread_id, message_id, revision, party_a, party_b, task_key),
    FOREIGN KEY (outpost_id, project_id, thread_id, parent_id, parent_revision, party_a, party_b, task_key)
        REFERENCES messages (outpost_id, project_id, thread_id, message_id, revision, party_a, party_b, task_key)
        DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE observations (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    observation_id TEXT NOT NULL,
    message_id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    reporter_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind = 'reported_pickup'),
    observed_at TEXT NOT NULL,
    PRIMARY KEY (outpost_id, project_id, observation_id),
    FOREIGN KEY (outpost_id, project_id, message_id, revision, reporter_id)
        REFERENCES messages (outpost_id, project_id, message_id, revision, recipient_id)
);
