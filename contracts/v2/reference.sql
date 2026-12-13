-- Contract 2.0, reference projection 1. Both databases must enforce foreign keys.
CREATE TABLE outposts (
    outpost_id TEXT PRIMARY KEY NOT NULL,
    contract_major INTEGER NOT NULL CHECK (contract_major = 2),
    contract_minor INTEGER NOT NULL CHECK (contract_minor = 0),
    projection_revision INTEGER NOT NULL CHECK (projection_revision = 1)
);
CREATE TABLE participants (
    outpost_id TEXT NOT NULL REFERENCES outposts,
    instance_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    provider TEXT NOT NULL,
    surface TEXT NOT NULL,
    enrollment_ref TEXT NOT NULL,
    generation INTEGER NOT NULL CHECK (generation > 0),
    state TEXT NOT NULL CHECK (state IN ('active', 'revoked')),
    PRIMARY KEY (outpost_id, instance_id),
    UNIQUE (outpost_id, enrollment_ref)
);
CREATE TABLE projects (
    outpost_id TEXT NOT NULL REFERENCES outposts,
    project_id TEXT NOT NULL,
    audience_ref TEXT NOT NULL,
    external_ref TEXT,
    PRIMARY KEY (outpost_id, project_id)
);
CREATE TABLE principals (
    outpost_id TEXT NOT NULL REFERENCES outposts,
    principal_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('human','assistant')),
    fingerprint TEXT,
    PRIMARY KEY (outpost_id, principal_id),
    UNIQUE (outpost_id, fingerprint)
);
CREATE TABLE requests (
    outpost_id TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    target_id TEXT NOT NULL,
    operation TEXT NOT NULL,
    intent_hash TEXT NOT NULL,
    PRIMARY KEY (outpost_id, actor_id, request_id),
    UNIQUE (outpost_id, actor_id, request_id, project_id, target_id, operation),
    FOREIGN KEY (outpost_id, actor_id) REFERENCES principals,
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
    recipient_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    operation TEXT NOT NULL,
    body TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    submitted_at TEXT NOT NULL,
    authority_ref TEXT,
    actor_fingerprint TEXT,
    party_a TEXT GENERATED ALWAYS AS
        (CASE WHEN sender_id < recipient_id THEN sender_id ELSE recipient_id END) STORED,
    party_b TEXT GENERATED ALWAYS AS
        (CASE WHEN sender_id < recipient_id THEN recipient_id ELSE sender_id END) STORED,
    PRIMARY KEY (outpost_id, message_id),
    FOREIGN KEY (outpost_id, sender_id, request_id, project_id, message_id, operation)
        REFERENCES requests (outpost_id, actor_id, request_id, project_id, target_id, operation),
    UNIQUE (outpost_id, sender_id, request_id),
    UNIQUE (outpost_id, project_id, message_id, revision),
    UNIQUE (outpost_id, project_id, thread_id, message_id, revision, party_a, party_b),
    FOREIGN KEY (outpost_id, project_id) REFERENCES projects,
    FOREIGN KEY (outpost_id, sender_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, recipient_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, project_id, thread_id, parent_id, parent_revision, party_a, party_b)
        REFERENCES messages (outpost_id, project_id, thread_id, message_id, revision, party_a, party_b),
    CHECK ((operation = 'message' AND thread_id = message_id AND parent_id IS NULL AND parent_revision IS NULL)
        OR (operation = 'reply' AND parent_id IS NOT NULL AND parent_revision IS NOT NULL
            AND parent_id <> message_id AND parent_revision > 0))
);
CREATE INDEX inbox_order ON messages (outpost_id, project_id, recipient_id, submitted_at, message_id);
CREATE TABLE observations (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    observation_id TEXT NOT NULL,
    message_id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    reporter_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('recorded','picked_up','replied','completed','reviewed')),
    observed_at TEXT NOT NULL,
    evidence_ref TEXT NOT NULL,
    PRIMARY KEY (outpost_id, observation_id),
    FOREIGN KEY (outpost_id, reporter_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, project_id, message_id, revision) REFERENCES messages (outpost_id, project_id, message_id, revision)
);
CREATE TABLE tasks (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    creator_id TEXT NOT NULL,
    title TEXT NOT NULL,
    criteria TEXT NOT NULL,
    source_message_id TEXT,
    source_revision INTEGER,
    PRIMARY KEY (outpost_id, project_id, task_id),
    FOREIGN KEY (outpost_id, creator_id) REFERENCES principals,
    FOREIGN KEY (outpost_id, project_id) REFERENCES projects,
    FOREIGN KEY (outpost_id, project_id, source_message_id, source_revision)
        REFERENCES messages (outpost_id, project_id, message_id, revision),
    CHECK ((source_message_id IS NULL) = (source_revision IS NULL))
);
CREATE TABLE transitions (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    authority_ref TEXT NOT NULL,
    actor_fingerprint TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('post','claim','release','recover','reconcile','close')),
    expected_revision INTEGER NOT NULL CHECK (expected_revision >= 0),
    revision INTEGER NOT NULL CHECK (revision = expected_revision + 1),
    claim_id TEXT,
    detail TEXT,
    result_ref TEXT,
    claim_mode TEXT CHECK (claim_mode IN ('human', 'directed', 'automatic')),
    disposition TEXT CHECK (disposition IN ('hold', 'reoffer')),
    CHECK ((action = 'claim') = (claim_mode IS NOT NULL)),
    CHECK ((action = 'reconcile') = (disposition IS NOT NULL)),
    PRIMARY KEY (outpost_id, project_id, task_id, revision),
    UNIQUE (outpost_id, actor_id, request_id),
    FOREIGN KEY (outpost_id, project_id, task_id) REFERENCES tasks,
    FOREIGN KEY (outpost_id, actor_id, request_id, project_id, task_id, action)
        REFERENCES requests (outpost_id, actor_id, request_id, project_id, target_id, operation),
    CHECK ((action = 'post') = (revision = 1)),
    CHECK ((action = 'post') = (claim_id IS NULL))
);
CREATE UNIQUE INDEX claim_per_checkout ON transitions (outpost_id, claim_id) WHERE action = 'claim';
CREATE TABLE updates (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    authority_ref TEXT NOT NULL,
    actor_fingerprint TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    update_id TEXT NOT NULL,
    claim_id TEXT,
    body TEXT NOT NULL,
    links TEXT NOT NULL,
    operation TEXT NOT NULL DEFAULT 'update' CHECK (operation = 'update'),
    PRIMARY KEY (outpost_id, update_id),
    UNIQUE (outpost_id, actor_id, request_id),
    FOREIGN KEY (outpost_id, project_id, task_id) REFERENCES tasks,
    FOREIGN KEY (outpost_id, actor_id, request_id, project_id, update_id, operation)
        REFERENCES requests (outpost_id, actor_id, request_id, project_id, target_id, operation)
);
