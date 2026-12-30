# FWAF Reporting Prototype — Gap Closure v0.2

- Stage: FWAF-GAP-CLOSURE-002
- Status: IMPLEMENTED ON ISOLATED BRANCH — RUNTIME VALIDATION PENDING
- Base: main at 1ec2c549fa06cf2acfdb5d5c4520b1774264c8d7
- Branch: fwaf/gap-closure-runtime-context-v0.2

## Scope

Separate the synthetic fixture from actual GitHub Actions runtime metadata. Runtime-owned values are read from the GitHub Actions environment, validated, and bound into the event before validation, hashing, manifest generation and reporting.

## Runtime fields

The implementation requires repository, run ID, run number, run attempt, source commit SHA, ref, event name, actor, workflow name, workflow ref and workflow-definition SHA. Source commit and workflow-definition commit are stored separately. Runtime values override corresponding fixture source, run and trigger fields; the validator rejects inconsistent values.

## Tests

The existing 22 reporting-contract tests are retained. Ten runtime-context tests are added, for 32 total: missing/invalid fields, fixture override, repository and actor validation, event validation, distinct workflow/source SHAs, and digest sensitivity to runtime mutation.

## Reporting

The workflow writes the Markdown report to GitHub Actions GITHUB_STEP_SUMMARY and prints the manifest and output digests to the job log. No artifact upload or external service is introduced.

## Security and assurance limits

The runtime fields are values reported by the GitHub Actions environment. They are not cryptographic attestations, do not independently prove actor identity or source integrity, and do not establish authority or legal effect. The fixture remains synthetic-only; workflow remains manual-only; permissions remain contents: read; checkout remains SHA-pinned with credential persistence disabled. No secrets, private data, external side effects, laptop execution, paid service, or production operation is introduced.

## Validation status

Source and workflow changes are prepared on an isolated branch. Runtime validation requires a GitHub Actions run. The PR will remain draft until the 32 tests and runtime-bound output are verified. No merge is performed.
