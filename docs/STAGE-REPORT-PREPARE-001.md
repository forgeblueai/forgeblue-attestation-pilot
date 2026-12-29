# Stage Report — Synthetic Attestation Harness Preparation

- Stage ID: FBG-ATT-PILOT-PREPARE-001
- Date: 2026-12-29
- Repository: `forgeblueai/forgeblue-attestation-pilot`
- Branch: `pilot/prepare-synthetic-harness-v0.1`
- Status: PREPARED — NOT EXECUTED

## Objective

Prepare a synthetic-only Python/GnuPG test harness and a manually triggered GitHub Actions workflow on a dedicated public repository, without using the user's laptop or touching private Governance repositories.

## Changes

1. Added `tests/test_attestation_pilot.py` with 15 unittest cases.
2. Added `.github/workflows/synthetic-attestation-pilot.yml`.
3. Added `PILOT-BOUNDARIES.md`.
4. Added `SECURITY-REVIEW.md`.
5. Updated `README.md`.
6. Added this stage report.

## Workflow controls

- Trigger: `workflow_dispatch` only.
- Runner: standard `ubuntu-24.04` GitHub-hosted runner.
- Job timeout: five minutes.
- Permissions: `contents: read` only.
- Checkout action: pinned to full commit SHA `11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2).
- Checkout credential persistence: disabled.
- No repository secrets referenced.
- No cross-repository checkout or access.
- No artifact upload.
- No push, pull-request, schedule, or release trigger.
- No workflow run has been started.

## Test coverage

The suite defines T01–T15 for:
- detached OpenPGP signature verification;
- payload tampering;
- dummy-document digest binding;
- wrong/unknown public key;
- nonce replay and expiry;
- duplicate event ID;
- decision/scope mutation;
- synthetic key-revocation registry status;
- missing authority source;
- explicit unauthorized fixture;
- evidence read-back hash;
- corrupted signature;
- exact-byte / line-ending integrity;
- refusal to infer civil identity from account attribution.

## Static review outcome

`CONDITIONAL PASS FOR PREPARATION ONLY`.

The review found the workflow narrowly scoped and manually triggered. It uses a standard hosted runner, read-only repository permission, a SHA-pinned checkout action, disabled credential persistence, no secrets, and no artifact upload.

Known limitations are documented in `SECURITY-REVIEW.md`. In particular:
- replay/expiry/event uniqueness are in-memory demonstrations, not durable distributed controls;
- key revocation is represented by a synthetic registry flag, not an OpenPGP revocation certificate;
- the test authority predicate is not a production authorization engine;
- T15 is a status-mapping test, not civil identity proofing;
- no runtime test result exists yet.

## Execution status

- Python tests: NOT RUN.
- GnuPG key generation: NOT RUN.
- Workflow: NOT DISPATCHED.
- Runner usage: none observed.
- Private key: none generated.
- Signature: none created.
- Artifacts: none generated.
- Laptop: not used for test execution.
- Paid resources: none used or provisioned.

## Boundaries preserved

No real identity data, real signing key, Founder Declaration, Charter, private Governance content, production credential, customer data, or FADM interface was used. No private repository, Governance PR, main branch, permission, deployment, or runtime policy was changed.

## Next gate

Perform an independent review of the exact branch contents and workflow configuration. Only after that review should the synthetic workflow be manually dispatched. Any real key enrollment, real signing, Charter adoption, Founder Declaration execution, production verifier, or FADM action remains separately gated and unauthorized.
