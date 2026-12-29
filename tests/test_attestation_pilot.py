"""Synthetic-only tests for the ForgeBlue internal attestation pilot.

No real identity, authority, governance artifact, credential, or persistent key is used.
The OpenPGP key pair is generated inside a temporary directory and removed at teardown.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_authority(authority_source: str | None) -> bool:
    """The pilot fixture intentionally has no authority source."""
    return bool(authority_source and authority_source != "PILOT-TEST-AUTHORITY-NONE")


def verify_artifact_binding(document: bytes, declared_digest: str) -> bool:
    return sha256(document) == declared_digest


def key_is_accepted(fingerprint: str, registry: dict[str, str]) -> bool:
    return registry.get(fingerprint) == "VALID"


def identity_status_from_account_attribution(account_login: str | None) -> str:
    """GitHub account attribution alone never establishes civil identity."""
    return "IDENTITY NOT INDEPENDENTLY VERIFIED" if account_login else "NO ACCOUNT ATTRIBUTION"


def validate_event(
    *,
    event_id: str,
    nonce: str,
    expires_at: datetime,
    used_nonces: set[str],
    seen_events: set[str],
    authority_source: str | None,
    now: datetime,
) -> tuple[bool, str]:
    if not event_id or event_id in seen_events:
        return False, "duplicate-or-missing-event"
    if not nonce or nonce in used_nonces:
        return False, "replay-or-missing-nonce"
    if expires_at <= now:
        return False, "expired"
    if not authority_source:
        return False, "missing-authority-source"
    if not verify_authority(authority_source):
        return False, "not-authorized"
    return True, "accepted"


class AttestationPilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="fb-attestation-pilot-")
        cls.root = Path(cls.temp.name)
        cls.gpg_home = cls.root / "gnupg"
        cls.other_home = cls.root / "other-gnupg"
        cls.gpg_home.mkdir(mode=0o700)
        cls.other_home.mkdir(mode=0o700)
        cls.env = {**os.environ, "GNUPGHOME": str(cls.gpg_home)}
        cls.other_env = {**os.environ, "GNUPGHOME": str(cls.other_home)}
        cls._generate_key(cls.gpg_home, cls.env, "PILOT-SUBJECT-0001")
        cls._generate_key(cls.other_home, cls.other_env, "PILOT-SUBJECT-0002")
        cls.fingerprint = cls._fingerprint(cls.gpg_home, cls.env)
        cls.other_fingerprint = cls._fingerprint(cls.other_home, cls.other_env)
        cls.public_key = cls.root / "pilot-public-key.asc"
        cls._run(
            ["gpg", "--batch", "--armor", "--export", cls.fingerprint],
            env=cls.env,
            stdout_path=cls.public_key,
        )
        cls.payload = (
            "schema_version: FBG-ATTESTATION-PAYLOAD/1\n"
            "event_id: FBG-PILOT-EVT-0001\n"
            "subject_id: PILOT-SUBJECT-0001\n"
            f"key_fingerprint: {cls.fingerprint}\n"
            "nonce: synthetic-fresh-nonce-0001\n"
            "decision: APPROVE_TEST_ONLY\n"
            "target_id: PILOT-DUMMY-DOC-0001\n"
            "target_version: 0.1\n"
            "target_sha256: "
            + sha256(b"synthetic dummy document v0.1\n")
            + "\n"
            "scope: synthetic-pilot-verification-only\n"
            "exclusions: no-governance-effect,no-real-identity,no-runtime-permission\n"
            "authority_source: PILOT-TEST-AUTHORITY-NONE\n"
            "created_at: 2026-12-29T00:00:00Z\n"
            "expires_at: 2099-12-31T23:59:59Z\n"
        ).encode("utf-8")
        cls.payload_path = cls.root / "payload.txt"
        cls.payload_path.write_bytes(cls.payload)
        cls.signature_path = cls.root / "payload.sig"
        cls._sign(cls.gpg_home, cls.env, cls.fingerprint, cls.payload_path, cls.signature_path)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    @staticmethod
    def _run(
        command: list[str],
        *,
        env: dict[str, str],
        stdout_path: Path | None = None,
    ) -> subprocess.CompletedProcess:
        if stdout_path is not None:
            with stdout_path.open("wb") as stream:
                return subprocess.run(
                    command, env=env, stdin=subprocess.DEVNULL,
                    stdout=stream, stderr=subprocess.PIPE, check=False,
                )
        return subprocess.run(
            command, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )

    @classmethod
    def _generate_key(cls, home: Path, env: dict[str, str], label: str) -> None:
        batch = home.parent / f"{label}.batch"
        batch.write_text(
            "Key-Type: eddsa\n"
            "Key-Curve: ed25519\n"
            "Key-Usage: sign\n"
            "Name-Real: " + label + "\n"
            "Name-Email: " + label.lower() + "@invalid.example\n"
            "Expire-Date: 1d\n"
            "%no-protection\n"
            "%commit\n",
            encoding="utf-8",
            newline="\n",
        )
        result = cls._run(["gpg", "--batch", "--generate-key", str(batch)], env=env)
        if result.returncode != 0:
            raise RuntimeError("Unable to create ephemeral test key: " + result.stderr.decode(errors="replace"))

    @classmethod
    def _fingerprint(cls, home: Path, env: dict[str, str]) -> str:
        result = cls._run(
            ["gpg", "--batch", "--with-colons", "--list-secret-keys"],
            env=env,
        )
        if result.returncode != 0:
            raise RuntimeError("Unable to read ephemeral test-key fingerprint")
        for line in result.stdout.decode().splitlines():
            fields = line.split(":")
            if fields[0] == "fpr":
                return fields[9]
        raise RuntimeError("No test-key fingerprint found")

    @classmethod
    def _sign(
        cls, home: Path, env: dict[str, str], fingerprint: str,
        payload: Path, signature: Path,
    ) -> None:
        result = cls._run(
            ["gpg", "--batch", "--yes", "--local-user", fingerprint,
             "--output", str(signature), "--detach-sign", str(payload)],
            env=env,
        )
        if result.returncode != 0:
            raise RuntimeError("Unable to sign synthetic payload: " + result.stderr.decode(errors="replace"))

    @classmethod
    def _verify(cls, home: Path, env: dict[str, str], payload: Path, signature: Path) -> bool:
        result = cls._run(
            ["gpg", "--batch", "--status-fd", "1", "--verify", str(signature), str(payload)],
            env=env,
        )
        return result.returncode == 0 and b"[GNUPG:] VALIDSIG " in result.stdout

    def test_T01_original_signature_verifies_but_authority_is_not_granted(self):
        self.assertTrue(self._verify(self.gpg_home, self.env, self.payload_path, self.signature_path))
        self.assertFalse(verify_authority("PILOT-TEST-AUTHORITY-NONE"))

    def test_T02_one_byte_payload_change_invalidates_signature(self):
        changed = self.root / "changed-byte.txt"
        changed.write_bytes(self.payload[:-1] + bytes([self.payload[-1] ^ 1]))
        self.assertFalse(self._verify(self.gpg_home, self.env, changed, self.signature_path))

    def test_T03_replaced_dummy_document_fails_digest_binding(self):
        original = b"synthetic dummy document v0.1\n"
        replacement = b"synthetic dummy document replaced\n"
        declared_digest = sha256(original)
        self.assertTrue(verify_artifact_binding(original, declared_digest))
        self.assertFalse(verify_artifact_binding(replacement, declared_digest))

    def test_T04_different_public_key_cannot_verify_signature(self):
        self.assertFalse(self._verify(self.other_home, self.other_env, self.payload_path, self.signature_path))

    def test_T05_reused_nonce_is_rejected(self):
        now = datetime.now(timezone.utc)
        used = {"already-used-nonce"}
        ok, reason = validate_event(
            event_id="EVT-2", nonce="already-used-nonce",
            expires_at=now + timedelta(minutes=5), used_nonces=used,
            seen_events=set(), authority_source="PILOT-TEST-AUTHORITY-NONE", now=now,
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "replay-or-missing-nonce")

    def test_T06_expired_challenge_is_rejected(self):
        now = datetime.now(timezone.utc)
        ok, reason = validate_event(
            event_id="EVT-3", nonce="fresh-nonce",
            expires_at=now - timedelta(seconds=1), used_nonces=set(),
            seen_events=set(), authority_source="PILOT-TEST-AUTHORITY-NONE", now=now,
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "expired")

    def test_T07_duplicate_event_id_is_rejected(self):
        now = datetime.now(timezone.utc)
        ok, reason = validate_event(
            event_id="EVT-1", nonce="fresh-nonce",
            expires_at=now + timedelta(minutes=5), used_nonces=set(),
            seen_events={"EVT-1"}, authority_source="PILOT-TEST-AUTHORITY-NONE", now=now,
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "duplicate-or-missing-event")

    def test_T08_decision_or_scope_mutation_invalidates_signature(self):
        changed = self.root / "changed-scope.txt"
        changed.write_bytes(self.payload.replace(b"synthetic-pilot-verification-only", b"production"))
        self.assertFalse(self._verify(self.gpg_home, self.env, changed, self.signature_path))

    def test_T09_revoked_key_is_rejected_by_test_registry(self):
        test_key_registry = {self.fingerprint: "REVOKED"}
        self.assertFalse(key_is_accepted(self.fingerprint, test_key_registry))
        test_key_registry[self.fingerprint] = "VALID"
        self.assertTrue(key_is_accepted(self.fingerprint, test_key_registry))

    def test_T10_missing_authority_source_fails_validation(self):
        now = datetime.now(timezone.utc)
        ok, reason = validate_event(
            event_id="EVT-10", nonce="fresh-nonce",
            expires_at=now + timedelta(minutes=5), used_nonces=set(),
            seen_events=set(), authority_source=None, now=now,
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "missing-authority-source")

    def test_T11_none_authority_is_never_authorized(self):
        self.assertFalse(verify_authority("PILOT-TEST-AUTHORITY-NONE"))

    def test_T12_readback_bytes_reproduce_original_hash(self):
        readback = self.root / "readback.txt"
        readback.write_bytes(self.payload_path.read_bytes())
        self.assertEqual(sha256(readback.read_bytes()), sha256(self.payload))

    def test_T13_corrupted_detached_signature_is_rejected(self):
        corrupt = self.root / "corrupt.sig"
        data = bytearray(self.signature_path.read_bytes())
        data[len(data) // 2] ^= 1
        corrupt.write_bytes(data)
        self.assertFalse(self._verify(self.gpg_home, self.env, self.payload_path, corrupt))

    def test_T14_line_ending_change_invalidates_exact_byte_signature(self):
        crlf = self.root / "crlf-payload.txt"
        crlf.write_bytes(self.payload.replace(b"\n", b"\r\n"))
        self.assertNotEqual(sha256(crlf.read_bytes()), sha256(self.payload))
        self.assertFalse(self._verify(self.gpg_home, self.env, crlf, self.signature_path))

    def test_T15_github_account_attribution_is_not_identity_proof(self):
        identity_status = identity_status_from_account_attribution("forgeblueai")
        self.assertEqual(identity_status, "IDENTITY NOT INDEPENDENTLY VERIFIED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
