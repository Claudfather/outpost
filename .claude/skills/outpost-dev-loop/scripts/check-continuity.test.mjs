import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash, generateKeyPairSync, randomUUID, sign } from 'node:crypto';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const script = fileURLToPath(new URL('./check-continuity.mjs', import.meta.url));
const digest = data => createHash('sha256').update(data).digest('hex');
const key = () => generateKeyPairSync('ed25519');

// Synthetic setup only. No real provider identifiers, keys or messages.
function fixture({ keys = [key(), key()], self = false, repeat = false } = {}) {
  const board = randomUUID(), project = randomUUID(), actors = [randomUUID(), randomUUID()];
  const prefix = ['outpost-trial-only', 'abcdef012345'];
  return keys.map(({ publicKey, privateKey }, i) => {
    const actor = actors[i];
    const first = String(i).repeat(24);
    const next = repeat ? first : String(i + 2).repeat(24);
    const pair = [...prefix, 'pair', 'Same name', actor, first].join('|');
    const body = 'Test note';
    const action = [...prefix, board, project, actor, 'message', actors[self ? i : 1 - i],
      randomUUID(), '1', body, digest(body), randomUUID(), 'g1', next].join('|');
    const proof = value => sign(null, Buffer.from(value), privateKey);
    const signature = proof(action);
    return {
      publicKey: Buffer.from(publicKey.export({ format: 'jwk' }).x, 'base64url').toString('hex'),
      pair, pairSignature: proof(pair).toString('hex'),
      action, actionSignature: signature.toString('hex'), signatureDigest: digest(signature),
    };
  });
}

function run(input, expected, ...args) {
  const result = spawnSync(process.execPath, [script, ...args], { input, encoding: 'utf8' });
  assert.equal(result.status, expected);
  if (expected) {
    assert.equal(result.stdout, '');
    assert.equal(result.stderr.trim(), 'Continuity check failed. Inspect the original records privately.');
  } else {
    assert.match(result.stdout, args.length ? /Messages unchecked/ : /Offline signatures only/);
  }
}

test('pairing alone cannot count as continuity', () => {
  const pairs = fixture().map(({ publicKey, pair, pairSignature }) => ({ publicKey, pair, pairSignature }));
  run(JSON.stringify(pairs), 0, '--pairs');
  run(JSON.stringify(pairs), 1);
  pairs[0].pairSignature = pairs[1].pairSignature;
  run(JSON.stringify(pairs), 1, '--pairs');
});

test('same label with separate keys works, two identities with one key fail', () => {
  run(JSON.stringify(fixture()), 0);
  const shared = key();
  run(JSON.stringify(fixture({ keys: [shared, shared] })), 1);
});

test('even signed self-addressed messages and reused challenges fail this paired test', () => {
  run(JSON.stringify(fixture({ self: true })), 1);
  run(JSON.stringify(fixture({ repeat: true })), 1);
});

test('reject changed evidence and malformed input without displaying it', () => {
  const rows = fixture();
  for (const field of Object.keys(rows[0])) {
    const altered = structuredClone(rows);
    altered[0][field] = rows[1][field];
    run(JSON.stringify(altered), 1);
  }
  rows[0].action = rows[0].action.replace('Test note', 'Changed').replace(digest('Test note'), digest('Changed'));
  run(JSON.stringify(rows), 1);
  run('private-input-marker {', 1);
});
