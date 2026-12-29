# FWAF Synthetic Reporting Contract Prototype

Status: prototype v0.1 — synthetic-only; not adopted; not production-ready.

## Purpose

Demonstrate a minimal contract that transforms a synthetic workflow event into:
1. a deterministic event JSON representation;
2. a SHA-256 evidence manifest;
3. a Markdown run report.

## Development commands

The implementation uses only the Python standard library.

    python3 -m unittest discover -s fwaf_prototype/tests -p 'test_*.py' -v
    python3 fwaf_prototype/fwaf_report.py --input fwaf_prototype/fixtures/synthetic_run.json --output-dir ./out

The intended acceptance run is the manual GitHub Actions workflow on a standard ubuntu-24.04 hosted runner. No laptop execution is required.

## Contract boundaries

- Accepts synthetic data only.
- Rejects secret use and external side effects.
- Supports only W0/W1 in this prototype.
- Uses a deliberately small event schema and fixed outcome vocabulary.
- Does not use third-party Python packages.
- Does not upload artifacts; generated report and manifest are printed to the run log.

## Important limitations

- The JSON encoder is deterministic for this Python implementation but is not RFC 8785 JCS.
- No trusted timestamp, append-only ledger, durable replay store, independent checkpoint, key registry, or multi-actor approval exists.
- No identity, authority, ownership, legal capacity, or organizational adoption is established.
- The prototype is not a policy engine and must not be used to authorize real operations.
- The event and evidence fixture are synthetic examples, not evidence of a real workflow execution.
