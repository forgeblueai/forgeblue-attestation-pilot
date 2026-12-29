# Synthetic Pilot Boundaries

## Purpose

This repository is a public, synthetic-only test harness. It is not a governance system,
identity service, approval engine, key registry, or production verifier.

## Allowed content

- Synthetic identifiers and dummy documents.
- Temporary OpenPGP keys generated inside an ephemeral test process.
- Test code and non-sensitive test output.

## Prohibited content

- Real personal identity data or identity documents.
- Real ForgeBlue governance records, including the Charter and Founder Declaration.
- Real signing keys, passphrases, tokens, recovery codes, or credentials.
- Private repository contents, customer data, production data, or confidential business data.

## Security semantics

A valid OpenPGP signature proves only that the signed bytes verify under the supplied
public key. It does not prove civil identity, authority, ownership, legal capacity, or
organizational approval.

The synthetic fixture deliberately uses
`PILOT-TEST-AUTHORITY-NONE`. It must remain unauthorized even when its signature is valid.

The test key is generated in a temporary directory and removed when the test process exits.
No private key is uploaded as a workflow artifact.

## Workflow boundary

The GitHub Actions workflow is manually triggered only (`workflow_dispatch`).
It requests read-only repository permission, uses a standard GitHub-hosted runner,
does not access other repositories, does not use repository secrets, and does not upload
artifacts. It is not connected to ForgeBlue Governance or FADM.

## Execution and approval

The workflow must not be changed to run on push, pull request, schedule, or release events
without a separate review and explicit authorization.

A passing test suite is only a technical pilot result. It does not authorize real key
enrollment, real signing, Charter adoption, Founder Declaration execution, delegation,
production integration, or FADM release.
