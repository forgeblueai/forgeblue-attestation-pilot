# forgeblue-attestation-pilot

Public synthetic-only test repository for bounded, non-operative prototypes.

## Original attestation pilot

- The original synthetic OpenPGP pilot workflow is manual-dispatch only.
- Runtime run 52561399319 completed successfully on 2026-12-29.
- All 15 original attestation tests passed.
- This result is a synthetic proof-of-concept only; it does not prove identity, authority, ownership, legal capacity, or organizational approval.
- The original static security review predates that run and should be read with its historical scope.

## FWAF reporting-contract prototype

A separate synthetic-only reporting prototype is being prepared under fwaf_prototype/. It validates a minimal event contract and generates an event JSON file, SHA-256 evidence manifest, and Markdown report.

- Dedicated workflow: .github/workflows/fwaf-reporting-prototype.yml
- Trigger: workflow_dispatch only.
- Runner: standard ubuntu-24.04 hosted runner.
- Permissions: contents: read.
- Checkout Action: pinned by full commit SHA; persist-credentials disabled.
- No secrets references, OIDC, cross-repository access, external calls, or artifact upload.
- 22 unit tests are authored; runtime execution remains pending.
- PR #2 was squash-merged into main; merge commit: `85ebda7756b14a6e070a60dff984d255ea8d4f1f`. The workflow is now present on the default branch.

See fwaf_prototype/README.md, fwaf_prototype/SECURITY-BOUNDARIES.md, and docs/FWAF-REPORTING-PROTOTYPE-STAGE-REPORT-001.md.

## Global safety semantics

This repository is not a governance system, identity service, approval engine, key registry, or production verifier. No real identity data, real signing keys, credentials, private Governance documents, customer data, or production data may be added.

A valid signature, event, report, or digest does not establish civil identity, authority, ownership, legal capacity, or organizational approval. The prototypes do not authorize real key enrollment, signing, Charter adoption, delegation, production integration, or FADM release.

## Running

Both workflows are manual-dispatch only. Do not add push, pull_request, schedule, release, or other automatic triggers without separate security review and explicit authorization. Generated FWAF output is printed to the run log and is not uploaded as an artifact.
