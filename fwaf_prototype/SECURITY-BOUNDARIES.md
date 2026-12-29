# FWAF Prototype Security Boundaries

## Allowed
- Synthetic identifiers, timestamps, repository labels, and inline dummy evidence.
- Python standard-library execution on the standard GitHub-hosted Ubuntu runner.
- Read-only repository checkout.

## Forbidden
- Real identity, governance, customer, production, or confidential data.
- Real secrets, tokens, credentials, signing keys, or environment variables used as data.
- External network calls, cloud provisioning, package publishing, deployments, and cross-repository access.
- Workflow permissions beyond contents: read.
- Artifact upload or persistent storage of generated output.
- Treating a valid report/hash as proof of authorization or independent audit.

## Workflow controls
- workflow_dispatch only.
- ubuntu-24.04 standard hosted runner.
- Five-minute timeout.
- Third-party checkout Action pinned by full commit SHA.
- persist-credentials: false.
- No secrets references, no id-token: write, no write permissions, no artifact upload.
- Output is printed to the workflow log and is not retained as a separate artifact.

## Fail-closed rules
The prototype rejects:
- non-synthetic data classification;
- any declared secret use;
- any external side effect;
- unsupported risk tiers or outcomes;
- duplicate JSON keys and evidence IDs;
- malformed UTF-8, non-finite numbers, unknown top-level fields, and malformed timestamps;
- oversized input and inconsistent duration/timestamp values.

## Non-claims
A passing test does not prove that the event is truthful, that the actor is a real person, that a policy is authoritative, or that a workflow was actually executed. SHA-256 provides integrity binding only relative to the bytes and trust context supplied. This is not a production audit ledger.
