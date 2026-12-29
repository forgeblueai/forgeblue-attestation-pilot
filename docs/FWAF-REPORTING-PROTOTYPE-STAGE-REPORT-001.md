# FWAF Reporting Contract Prototype — Stage Report

- Stage: FWAF-REPORTING-PROTOTYPE-001
- Version: 0.1
- Date: 2026-12-29
- Status: MERGED TO MAIN — RUNTIME EXECUTION NOT YET VERIFIED
- Merged to: main
- PR: https://github.com/forgeblueai/forgeblue-attestation-pilot/pull/2
- Merge commit: 85ebda7756b14a6e070a60dff984d255ea8d4f1f
- Repository: forgeblueai/forgeblue-attestation-pilot

## Scope

Build a synthetic-only reporting-contract prototype to demonstrate structured workflow event validation, deterministic event serialization, SHA-256 evidence manifest generation, and Markdown report generation.

## Deliverables

- fwaf_prototype/fwaf_report.py — standard-library event parser, validator, deterministic serializer, manifest generator, and report generator.
- fwaf_prototype/fixtures/synthetic_run.json — synthetic illustrative fixture.
- fwaf_prototype/tests/test_fwaf_report.py — 22 unit tests.
- .github/workflows/fwaf-reporting-prototype.yml — manual-only workflow_dispatch on ubuntu-24.04.
- fwaf_prototype/README.md — usage and limitations.
- fwaf_prototype/SECURITY-BOUNDARIES.md — safety boundary and fail-closed rules.

## Technical behavior

- Strict UTF-8 JSON parsing; duplicate keys, non-finite values, BOM, and oversized input are rejected.
- Exact top-level contract shape; unsupported event types, risk tiers, outcomes and policy decisions are rejected.
- Only W0/W1 and synthetic data are accepted.
- Any declared secret use or external side effect is rejected.
- Event and evidence bytes are SHA-256 bound.
- Evidence manifest records evidence ID, media type, byte size, digest and synthetic provenance.
- Report includes event ID, source commit, trigger, risk tier, policy decision, outcome, duration, safety boundary, evidence table and integrity digests.
- The prototype uses no third-party Python packages.

## Workflow controls

- workflow_dispatch only; no push, pull_request, schedule or release trigger.
- Standard GitHub-hosted ubuntu-24.04 runner.
- Five-minute job timeout.
- contents: read only.
- actions/checkout pinned to full commit SHA d23441a48e516b6c34aea4fa41551a30e30af803.
- persist-credentials: false.
- No secrets references, OIDC, cross-repository checkout, artifact upload, external service calls or persistent output storage.

## Runtime status

- 22 tests are authored.
- PR #2 was squash-merged to main after explicit Owner approval.
- The workflow has not been dispatched in this stage.
- Test pass/fail results are therefore NOT YET VERIFIED.
- No event, manifest or report from an actual GitHub runner execution is claimed.
- The sample fixture is illustrative synthetic data and does not represent a real workflow run.

## Limitations

- Deterministic Python JSON serialization is not RFC 8785 JCS.
- No durable event ledger, replay database, trusted timestamp, independent checkpoint, cryptographic signature, key lifecycle, multi-actor approval or policy authority.
- No production readiness or real-world authorization claim.
- The workflow logs print the generated report and manifest; no artifact is uploaded or retained separately.
- The workflow's actual runtime and current hosted-runner cost/quota conditions remain unverified.

## Non-effects

No existing Workflow was edited. No automatic trigger was added. No secrets, settings, permissions, branches protection, rulesets, production resources, deployments or private repositories were accessed or changed. No laptop or paid service was used. No FADM or ForgeBlue Compute action was taken.

## Next gate

PR #2 is merged and the workflow is now on main. The available GitHub connection does not expose a workflow-dispatch operation; manually dispatch the FWAF Synthetic Reporting Prototype workflow from Actions. Inspect the 22 test results and generated report/manifest from the run log. Inspect the 22 test results and generated report/manifest from the run log. Any expansion beyond synthetic W0/W1 data requires a separate design and approval.
