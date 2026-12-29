# forgeblue-attestation-pilot

Synthetic-only test harness for the ForgeBlue internal attestation pilot. It contains no real identities, keys, governance records, or secrets.

## Current status

- Preparation branch: `pilot/prepare-synthetic-harness-v0.1`
- Execution: NOT RUN
- Workflow: manual dispatch only
- Test suite: 15 synthetic test cases
- Runtime target: standard GitHub-hosted `ubuntu-24.04` runner
- No local laptop execution is required.

## Contents

- `tests/test_attestation_pilot.py`: synthetic OpenPGP and validation tests.
- `.github/workflows/synthetic-attestation-pilot.yml`: manually triggered workflow.
- `PILOT-BOUNDARIES.md`: data and authority boundaries.
- `SECURITY-REVIEW.md`: static pre-execution review and known limitations.

## Safety semantics

A valid signature does not establish civil identity, authority, ownership, legal capacity, or organizational approval. The test payload intentionally uses `PILOT-TEST-AUTHORITY-NONE` and must remain unauthorized.

The temporary test key is generated inside a temporary GnuPG home during the test process. It is not uploaded as an artifact. Do not add real keys, secrets, identity documents, private governance files, or credentials to this repository.

## Running

The workflow is configured for `workflow_dispatch` only. Do not add automatic push, pull-request, schedule, or release triggers without a separate security review and explicit authorization.

The test suite has not yet been executed. Static review is not proof that the runner environment or all tests behave as expected.


## FWAF reporting-contract prototype

A separate synthetic-only reporting prototype is being prepared under `fwaf_prototype/`. It validates a minimal event contract and generates an event JSON file, SHA-256 evidence manifest, and Markdown report. Its dedicated workflow is manual-only at `.github/workflows/fwaf-reporting-prototype.yml`; it uses read-only permissions and does not upload artifacts. The prototype is not production-ready and does not grant authorization. See `fwaf_prototype/README.md`, `fwaf_prototype/SECURITY-BOUNDARIES.md`, and `docs/FWAF-REPORTING-PROTOTYPE-STAGE-REPORT-001.md`.

The reporting-prototype workflow has not yet been dispatched; its 18 test cases are authored but runtime results are not verified.
