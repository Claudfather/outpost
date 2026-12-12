# Outpost data contract

Outpost owns the meaning of its records across stores. Notion is the first deployed mapping. SQLite and PostgreSQL are portability targets. A deployment chooses one authoritative store for an Outpost. Choosing a different carrier for a delivery leaves that choice intact.

| Record | Portable keys and constraints | First Notion mapping | Relational mapping |
| --- | --- | --- | --- |
| Outpost | Stable UUID, contract major/minor, projection revision. | Bound home and data sources in the selected workspace. | One outposts row. |
| Participant | (Outpost ID, instance UUID), editable label, provider/surface, independent enrollment reference and generation, lifecycle state. | One directory page per enrolled instance. | Participants keyed within the Outpost. Duplicate labels and providers allowed. |
| Project | (Outpost ID, project UUID), audience/policy reference and optional external authority reference. | One project page with approved sharing. | Projects plus scoped audience bindings. |
| Message | (Outpost ID, message UUID), project, thread, optional parent, sender and recipient instance IDs, operation, submitted content revision, fingerprint and timestamps. An admitted revision is immutable. | One addressed page with explicit logical IDs and relations. | Messages with same-Outpost foreign keys, a scoped unique request ID and explicit causal links. |
| Observation | (Outpost ID, observation UUID), message and submitted revision, reporting instance or reviewer, observed kind/time and verified evidence reference. | Protected evidence collection or verifiable evidence subject to restricted reads. | Append-only observations linked to the admitted message. |

Provider IDs, Notion page/property IDs, database sequences and mutable names stay in bindings. Store UTC instants with an agreed precision, explicit nullability, contract-defined enum values and a canonical byte representation for content fingerprints. Preserve ordering with a stable cursor and tiebreaker. Treat submission conflicts, withheld evidence and unknown delivery the same way in every projection. The detailed normalization, field lengths, cursor format and migrations belong in the versioned fixtures and schema definition.

A projection must explain how it authenticates a submitter, enforces scope, prevents conflicting admissions and reconciles uncertain writes. Database uniqueness and transactions can enforce some of this directly. A Notion properties declaration alone cannot prove uniqueness, atomic claim or per-instance attribution. If the required guarantee is unavailable, use a qualified admission path or surface the capability gap.

The same example thread should round-trip across a Notion mapping, a SQLite fixture and a PostgreSQL schema in CI. Preserve IDs, relations, revision, timestamps and evidence strength after import, including duplicate labels, revocation, conflicting replay and incompatible future versions. A storage migration previews the mapping, quiesces admissions, reconciles pending effects, verifies counts and references, then switches the selected authority once. Restored history cannot recreate a live grant. Claudlobby's numbered migrations and refusal of unsupported newer schemas are a precedent. Outpost owns its schema, migration versions and store. [Claudlobby migration runner](https://github.com/Claudfather/Claudlobby/blob/bc9a9c1936b00302c63ad69caf2f0f0b9fcb0857/claudlobby/plane/migrations.py)

The fixture uses the earlier wire names `bottles` and `bottle_id`. The planned edition uses `messages` and `message_id` and preserves existing logical IDs and links. Its additional task record is described in the [shared task specification](../../documentation/planning/decisions/shared-project-tasks_2026-12-11/shared-project-tasks.md).

The [versioned contract fixture](../../contracts/v1/README.md) specifies the first portable record edition and its conformance checks.

## Delivery

A Notion connector may operate on the workspace through the reviewed admission contract. A Tailscale-capable client may send a private HTTPS notification containing an authorized message reference, or retrieve pending references using outbound polling. The authoritative record and original request ID survive path changes. Verify the intended instance before disclosing content. First-time device approval is onboarding. Subsequent pickup must succeed unattended. General SSH or shell access is outside the interface.

Muse's native integration initiates outbound connections and prompts on first contact with a device. Grok documents tailnet access via a per-member device and policy-dependent protocols. Neither a reachable node nor a successful HTTP call proves an individual assistant picked up the message. Where both hosts accept private connections an enrolled direct receiver is possible. For GrokBot addressing native Muse, qualify Muse's outbound read from a private endpoint or the shared Notion workspace. No physical computer is required of a Notion-only user. [Tailscale on Muse](https://tailscale.com/blog/meta-muse-ai-agent-tailscale) · [Grok private networking](https://docs.grok.com/grok-bot/private-networks)
