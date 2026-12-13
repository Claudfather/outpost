-- Reference projection 2. Both databases must enforce foreign keys.
CREATE TABLE outposts (
    outpost_id TEXT PRIMARY KEY NOT NULL,
    contract_major INTEGER NOT NULL CHECK (contract_major = 1),
    contract_minor INTEGER NOT NULL CHECK (contract_minor = 0),
    projection_revision INTEGER NOT NULL CHECK (projection_revision > 0)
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
CREATE TABLE bottles (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    bottle_id TEXT NOT NULL,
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
    party_a TEXT GENERATED ALWAYS AS
        (CASE WHEN sender_id < recipient_id THEN sender_id ELSE recipient_id END) STORED,
    party_b TEXT GENERATED ALWAYS AS
        (CASE WHEN sender_id < recipient_id THEN recipient_id ELSE sender_id END) STORED,
    PRIMARY KEY (outpost_id, bottle_id),
    UNIQUE (outpost_id, sender_id, request_id),
    UNIQUE (outpost_id, project_id, bottle_id, revision),
    UNIQUE (outpost_id, project_id, thread_id, bottle_id, revision, party_a, party_b),
    FOREIGN KEY (outpost_id, project_id) REFERENCES projects,
    FOREIGN KEY (outpost_id, sender_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, recipient_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, project_id, thread_id, parent_id, parent_revision, party_a, party_b)
        REFERENCES bottles (outpost_id, project_id, thread_id, bottle_id, revision, party_a, party_b),
    CHECK ((operation = 'message' AND thread_id = bottle_id AND parent_id IS NULL AND parent_revision IS NULL)
        OR (operation = 'reply' AND parent_id IS NOT NULL AND parent_revision IS NOT NULL
            AND parent_id <> bottle_id AND parent_revision > 0))
);
CREATE INDEX inbox_order ON bottles (outpost_id, project_id, recipient_id, submitted_at, bottle_id);
CREATE TABLE observations (
    outpost_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    observation_id TEXT NOT NULL,
    bottle_id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    reporter_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('recorded','picked_up','replied','completed','reviewed')),
    observed_at TEXT NOT NULL,
    evidence_ref TEXT NOT NULL,
    PRIMARY KEY (outpost_id, observation_id),
    FOREIGN KEY (outpost_id, reporter_id) REFERENCES participants,
    FOREIGN KEY (outpost_id, project_id, bottle_id, revision) REFERENCES bottles (outpost_id, project_id, bottle_id, revision)
);
