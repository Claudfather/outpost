-- The conformance runner checks every Outpost's version before this transaction.
-- Revision 1 is a synthetic, populated predecessor.
ALTER TABLE participants RENAME COLUMN participant_label TO display_name;
UPDATE outposts SET projection_revision = 2 WHERE projection_revision = 1;
