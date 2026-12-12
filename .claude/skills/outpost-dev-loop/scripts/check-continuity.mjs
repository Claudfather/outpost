// Offline review of two public trial transcripts. Never signs, enrolls or contacts anyone.
import { createHash, createPublicKey, verify } from 'node:crypto';
import { readFileSync } from 'node:fs';

const digest = data => createHash('sha256').update(data).digest('hex');
const uuid = /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/;
const nonce = /^[0-9a-f]{24}$/;

function check(ok) {
  if (!ok) throw new Error('invalid transcript');
}

function hex(value, bytes) {
  check(typeof value === 'string' && value.length === bytes * 2 && /^[0-9a-f]+$/.test(value));
  return Buffer.from(value, 'hex');
}

function fields(text, size) {
  check(typeof text === 'string' && /^[ -~]+$/.test(text));
  const parts = text.split('|');
  check(parts.length === size && parts.every(Boolean) && parts[0] === 'outpost-trial-only');
  return parts;
}

function readPair(row) {
  const [, run, kind, , actor, first] = fields(row.pair, 6);
  check(kind === 'pair' && /^[0-9a-f]{12}$/.test(run) && uuid.test(actor) && nonce.test(first));
  const key = createPublicKey({ format: 'jwk', key: {
    kty: 'OKP', crv: 'Ed25519', x: hex(row.publicKey, 32).toString('base64url')
  } });
  check(verify(null, Buffer.from(row.pair), key, hex(row.pairSignature, 64)));
  return { run, actor, first, key };
}

function readAction(row, { run, actor, key }) {
  const [, trial, board, project, sender, op, recipient, message, revision, body,
    bodyHash, request, generation, second] = fields(row.action, 14);
  check(trial === run && sender === actor && op === 'message' && revision === '1');
  check([board, project, recipient, message, request].every(id => uuid.test(id)));
  check(nonce.test(second) && generation === 'g1' && bodyHash === digest(body));
  const signature = hex(row.actionSignature, 64);
  check(digest(signature) === row.signatureDigest && verify(null, Buffer.from(row.action), key, signature));
  return { board, project, recipient, message, request, second };
}

try {
  const pairsOnly = process.argv.length === 3 && process.argv[2] === '--pairs';
  check(pairsOnly || process.argv.length === 2);
  const rows = JSON.parse(readFileSync(0, 'utf8'));
  check(Array.isArray(rows) && rows.length === 2 && rows[0].publicKey !== rows[1].publicKey);
  const [a, b] = rows.map(readPair);
  check(a.run === b.run && a.actor !== b.actor && a.first !== b.first);
  if (pairsOnly) {
    console.log('Two distinct pairing proofs verified. Messages unchecked.');
  } else {
    const left = readAction(rows[0], a), right = readAction(rows[1], b);
    check(left.board === right.board && left.project === right.project);
    check(left.recipient === b.actor && right.recipient === a.actor);
    check(left.message !== right.message && left.request !== right.request);
    check(new Set([a.first, left.second, b.first, right.second]).size === 4);
    console.log('Two distinct keys each verified a pairing and a matching message. Offline signatures only.');
  }
} catch {
  // Never echo malformed input, provider output or identifiers.
  console.error('Continuity check failed. Inspect the original records privately.');
  process.exitCode = 1;
}
