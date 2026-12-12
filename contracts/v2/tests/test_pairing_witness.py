"""Disposable two-client pairing experiment. Local signatures only. No network or SSH session."""

from datetime import datetime, timezone
import base64
import hashlib
import json
from pathlib import Path
from secrets import token_urlsafe
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def keygen(*args, data=None, check=True):
    return subprocess.run(["ssh-keygen", *args], input=data, capture_output=True, check=check)


def fingerprint(public):
    return hashlib.sha256(base64.b64decode(public[1], validate=True)).hexdigest()


class Client:
    def __init__(self, directory, label):
        self.key = directory / label
        self.id = str(uuid4())
        self.label = label
        keygen("-q", "-t", "ed25519", "-N", "", "-C", "disposable", "-f", str(self.key))
        self.public = self.key.with_suffix(".pub").read_text().split()[:2]
        self.fingerprint = fingerprint(self.public)

    def sign(self, challenge):
        # A fresh process reads this client's test key on each use.
        return keygen("-Y", "sign", "-f", str(self.key), "-n", "outpost-test", data=wire(challenge)).stdout


class Trial:
    def __init__(self, directory, observe_message=None):
        self.directory = directory
        conversation = json.loads(
            (Path(__file__).resolve().parents[2] / "v1/conversation.json").read_text()
        )
        self.outpost = conversation["outposts"][0]["outpost_id"]
        self.project = conversation["projects"][0]["project_id"]
        self.issued = {}
        self.members = {}
        self.confirmed_labels = {}
        self.observe_message = observe_message
        self.admitted = []

    def issue(self, actor, action, **fields):
        challenge = dict(
            outpost=self.outpost,
            project=self.project,
            principal=actor.id,
            op=action,
            nonce=token_urlsafe(24),
            **fields,
        )
        self.issued[challenge["nonce"]] = wire(challenge)
        return challenge

    def invite(self, client):
        # Models the owner's independent confirmation of the intended client's public fingerprint.
        self.confirmed_labels[client.id, client.fingerprint] = client.label
        return self.issue(client, "pair", fingerprint=client.fingerprint)

    def accept(self, request, signature, candidate=None):
        nonce = request["nonce"]
        actor = request["principal"]
        if self.issued.get(nonce) != wire(request):
            return False
        if request["op"] == "pair":
            if candidate is None or fingerprint(candidate) != request["fingerprint"]:
                return False
            signer = candidate
        else:
            signer = self.members.get(actor)
            if signer is None or request.get("recipient") not in self.members:
                return False
        # The trusted test verifier, outside the signer, selects the currently admitted public key.
        allowed = self.directory / "allowed"
        allowed.write_text(" ".join([actor, *signer]) + "\n")
        proof = self.directory / "signature"
        proof.write_bytes(signature)
        verified = keygen(
            "-Y",
            "verify",
            "-I",
            actor,
            "-n",
            "outpost-test",
            "-f",
            str(allowed),
            "-s",
            str(proof),
            data=wire(request),
            check=False,
        )
        if verified.returncode:
            return False
        del self.issued[nonce]
        if request["op"] == "pair":
            self.members[actor] = signer
        else:
            self.admitted.append(
                dict(
                    message_id=request["message_id"],
                    request_id=request["request_id"],
                    submitted_at=request["submitted_at"],
                    fingerprint=hashlib.sha256(request["body"].encode()).hexdigest(),
                    sender_id=actor,
                    recipient_id=request["recipient"],
                    body=request["body"],
                    actor_fingerprint=fingerprint(signer),
                )
            )
            if self.observe_message is not None:
                self.observe_message(self.confirmed_labels[actor, fingerprint(signer)], self.admitted[-1])
        return True


def scenario(case, observe_message=None):
    with TemporaryDirectory(prefix="outpost-pair-fixture-") as tmp:
        directory = Path(tmp)
        issuer = Trial(directory, observe_message)
        a, b = [Client(directory, name) for name in ("Reference A", "Reference B")]
        case.assertNotEqual(a.fingerprint, b.fingerprint)
        for client, other in ((a, b), (b, a)):
            invitation = issuer.invite(client)
            case.assertFalse(issuer.accept(invitation, other.sign(invitation), other.public))
            case.assertFalse(issuer.accept(invitation, other.sign(invitation), client.public))
            proof = client.sign(invitation)
            case.assertTrue(issuer.accept(invitation, proof, client.public))
            case.assertFalse(issuer.accept(invitation, proof, client.public))

        def message(sender, recipient, body):
            return issuer.issue(
                sender,
                "message",
                recipient=recipient.id,
                message_id=str(uuid4()),
                request_id=str(uuid4()),
                submitted_at=datetime.now(timezone.utc)
                .isoformat(timespec="milliseconds")
                .replace("+00:00", "Z"),
                body=body,
            )

        for sender, recipient in ((a, b), (b, a)):
            request = message(sender, recipient, f"Synthetic greeting from {sender.label}.")
            case.assertFalse(issuer.accept(request, recipient.sign(request)))
            proof = sender.sign(request)
            case.assertFalse(issuer.accept(dict(request, body="changed"), proof))
            case.assertTrue(issuer.accept(request, proof))
            case.assertFalse(issuer.accept(request, proof))
        pending = message(a, b, "In flight at revocation")
        proof = a.sign(pending)
        del issuer.members[a.id]
        case.assertFalse(issuer.accept(pending, proof))
        denied = message(a, b, "New request after revocation")
        case.assertFalse(issuer.accept(denied, a.sign(denied)))
        # A fresh operation for the surviving principal addresses its own inbox.
        last = message(b, b, "Synthetic continuity check after Reference A was disconnected.")
        case.assertTrue(issuer.accept(last, b.sign(last)))
        case.assertEqual([m["sender_id"] for m in issuer.admitted], [a.id, b.id, b.id])
        return dict(
            outpost=issuer.outpost,
            project=issuer.project,
            clients=[
                dict(id=c.id, label=c.label, fingerprint=c.fingerprint, active=c.id in issuer.members)
                for c in (a, b)
            ],
            admitted=issuer.admitted,
        )


class ReferencePair(unittest.TestCase):
    def test_one_time_pairing_attribution_and_independent_revocation(self):
        scenario(self)


if __name__ == "__main__":
    if sys.argv[1:] == ["--synthetic-records"]:
        print(json.dumps(scenario(unittest.TestCase())))
    else:
        unittest.main()
