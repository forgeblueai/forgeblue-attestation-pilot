"""Synthetic-only FWAF event, evidence-manifest, and report generator."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
OUTCOMES={"PASS","FAIL","BLOCKED","CANCELLED","SKIPPED","NEEDS_HUMAN_REVIEW"}
EVENT_TYPES={"workflow.requested","workflow.started","policy.evaluated","approval.requested","approval.granted","approval.denied","workflow.blocked","step.started","step.completed","step.failed","evidence.recorded","report.generated","workflow.completed","workflow.cancelled","workflow.superseded"}
TOP_LEVEL_KEYS={"schema_version","event_id","event_type","occurred_at","workflow","source","trigger","policy","execution","evidence","boundary"}
SHA40=re.compile(r"^[0-9a-f]{40}$")
EVENT_ID=re.compile(r"^[A-Z0-9][A-Z0-9._-]{5,79}$")
class ContractError(ValueError):
    """Input violates the synthetic event contract."""
def _unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ContractError(f"duplicate JSON key: {key}")
        result[key]=value
    return result
def _reject_constant(value):
    raise ContractError(f"non-standard JSON constant is forbidden: {value}")
def strict_loads(raw:bytes)->dict[str,Any]:
    if len(raw) > 65536:
        raise ContractError("input exceeds 64 KiB prototype limit")
    try:
        text=raw.decode("utf-8",errors="strict")
        if text.startswith("\ufeff"): raise ContractError("UTF-8 BOM is not allowed")
        value=json.loads(text,object_pairs_hook=_unique_object,parse_constant=_reject_constant)
    except (UnicodeDecodeError,json.JSONDecodeError,RecursionError) as exc:
        raise ContractError(f"invalid UTF-8 JSON: {exc}") from exc
    if not isinstance(value,dict): raise ContractError("event root must be a JSON object")
    return value
def canonical_json(value:Any)->bytes:
    """Deterministic prototype JSON; explicitly not an RFC 8785 implementation."""
    try:
        return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8",errors="strict")
    except (TypeError,ValueError,UnicodeEncodeError) as exc:
        raise ContractError(f"cannot encode prototype JSON: {exc}") from exc
def _require_string(value,field,max_len=256):
    if not isinstance(value,str) or not value or len(value)>max_len: raise ContractError(f"{field} must be a non-empty string of at most {max_len} characters")
    if any(ord(ch)<0x20 for ch in value): raise ContractError(f"{field} contains a control character")
    return value
def _valid_timestamp(value,field):
    text=_require_string(value,field,20)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",text): raise ContractError(f"{field} must use YYYY-MM-DDTHH:MM:SSZ")
    try: datetime.strptime(text,"%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc: raise ContractError(f"{field} is not a valid UTC timestamp") from exc
    return text
def validate_event(event):
    if set(event)!=TOP_LEVEL_KEYS: raise ContractError(f"top-level keys mismatch; missing={sorted(TOP_LEVEL_KEYS-set(event))}, unknown={sorted(set(event)-TOP_LEVEL_KEYS)}")
    if event["schema_version"]!="0.1": raise ContractError("unsupported schema_version")
    if not EVENT_ID.fullmatch(_require_string(event["event_id"],"event_id",80)): raise ContractError("event_id format is invalid")
    if not isinstance(event["event_type"],str) or event["event_type"] not in EVENT_TYPES: raise ContractError("unsupported event_type")
    _valid_timestamp(event["occurred_at"],"occurred_at")
    workflow=event["workflow"]
    if not isinstance(workflow,dict) or set(workflow)!={"workflow_id","version","run_id"}: raise ContractError("workflow fields are invalid")
    for key in ("workflow_id","version","run_id"): _require_string(workflow[key],f"workflow.{key}",128)
    source=event["source"]
    if not isinstance(source,dict) or set(source)!={"repository","commit_sha"}: raise ContractError("source fields are invalid")
    repository=_require_string(source["repository"],"source.repository",200)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repository): raise ContractError("source.repository must be owner/name")
    if not isinstance(source["commit_sha"],str) or not SHA40.fullmatch(source["commit_sha"]): raise ContractError("source.commit_sha must be a 40-character lowercase hex SHA")
    trigger=event["trigger"]
    if not isinstance(trigger,dict) or set(trigger)!={"event","actor"}: raise ContractError("trigger fields are invalid")
    _require_string(trigger["event"],"trigger.event",80); _require_string(trigger["actor"],"trigger.actor",128)
    policy=event["policy"]
    if not isinstance(policy,dict) or set(policy)!={"policy_id","risk_tier","decision"}: raise ContractError("policy fields are invalid")
    _require_string(policy["policy_id"],"policy.policy_id",128)
    if not isinstance(policy["risk_tier"],str) or policy["risk_tier"] not in {"W0","W1"}: raise ContractError("prototype accepts only W0/W1 synthetic workloads")
    if not isinstance(policy["decision"],str) or policy["decision"] not in {"ALLOW","DENY","REQUIRE_HUMAN_REVIEW"}: raise ContractError("unsupported policy decision")
    execution=event["execution"]
    if not isinstance(execution,dict) or set(execution)!={"outcome","started_at","completed_at","duration_seconds"}: raise ContractError("execution fields are invalid")
    if not isinstance(execution["outcome"],str) or execution["outcome"] not in OUTCOMES: raise ContractError("unsupported execution outcome")
    started=_valid_timestamp(execution["started_at"],"execution.started_at"); completed=_valid_timestamp(execution["completed_at"],"execution.completed_at")
    start_dt=datetime.strptime(started,"%Y-%m-%dT%H:%M:%SZ"); end_dt=datetime.strptime(completed,"%Y-%m-%dT%H:%M:%SZ")
    if end_dt < start_dt or int((end_dt-start_dt).total_seconds()) != execution["duration_seconds"] if isinstance(execution["duration_seconds"],int) and not isinstance(execution["duration_seconds"],bool) else True: raise ContractError("execution timestamps and duration_seconds are inconsistent")
    duration=execution["duration_seconds"]
    if isinstance(duration,bool) or not isinstance(duration,int) or not 0<=duration<=300: raise ContractError("duration_seconds must be an integer from 0 to 300")
    if policy["decision"]!="ALLOW" and execution["outcome"]=="PASS": raise ContractError("non-ALLOW policy decision cannot produce PASS")
    boundary=event["boundary"]
    if not isinstance(boundary,dict) or set(boundary)!={"data_classification","external_side_effects","secrets_used"}: raise ContractError("boundary fields are invalid")
    if boundary["data_classification"]!="SYNTHETIC": raise ContractError("only SYNTHETIC data is accepted")
    if boundary["external_side_effects"] is not False: raise ContractError("external side effects are forbidden")
    if boundary["secrets_used"] is not False: raise ContractError("secret use is forbidden")
    evidence=event["evidence"]
    if not isinstance(evidence,list) or len(evidence)>16: raise ContractError("evidence must be an array with at most 16 entries")
    seen=set()
    for item in evidence:
        if not isinstance(item,dict) or set(item)!={"evidence_id","name","media_type","content"}: raise ContractError("evidence item shape is invalid")
        evidence_id=_require_string(item["evidence_id"],"evidence.evidence_id",80)
        if evidence_id in seen: raise ContractError("duplicate evidence_id")
        seen.add(evidence_id)
        _require_string(item["name"],"evidence.name",128); _require_string(item["media_type"],"evidence.media_type",128)
        content=_require_string(item["content"],"evidence.content",8192)
        try: content.encode("utf-8",errors="strict")
        except UnicodeEncodeError as exc: raise ContractError("evidence content contains invalid Unicode") from exc
def _safe_cell(value):
    return value.replace("|","\\|").replace("\n"," ").replace("\r"," ")
def build_outputs(event,generated_at=None):
    validate_event(event)
    generated_at=generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    _valid_timestamp(generated_at,"generated_at")
    event_bytes=canonical_json(event)
    evidence_manifest=[]
    for item in event["evidence"]:
        raw=item["content"].encode("utf-8")
        evidence_manifest.append({"evidence_id":item["evidence_id"],"name":item["name"],"media_type":item["media_type"],"size_bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"provenance":"synthetic-inline-fixture"})
    manifest={"manifest_version":"0.1","event_id":event["event_id"],"event_sha256":hashlib.sha256(event_bytes).hexdigest(),"generated_at":generated_at,"evidence":evidence_manifest,"limitations":["prototype manifest; no independent timestamp authority","no immutable or external checkpoint","no claim of civil identity, authority, or legal effect"]}
    manifest_bytes=canonical_json(manifest)
    workflow,source,execution,policy=event["workflow"],event["source"],event["execution"],event["policy"]
    rows=["# FWAF Synthetic Run Report","",f"- Event ID: {event['event_id']}",f"- Generated at: {generated_at}",f"- Workflow: {_safe_cell(workflow['workflow_id'])} v{_safe_cell(workflow['version'])}",f"- Run ID: {_safe_cell(workflow['run_id'])}",f"- Source: {_safe_cell(source['repository'])} @ {source['commit_sha']}",f"- Trigger: {_safe_cell(event['trigger']['event'])} by {_safe_cell(event['trigger']['actor'])}",f"- Risk tier: {policy['risk_tier']}",f"- Policy decision: **{policy['decision']}**",f"- Outcome: **{execution['outcome']}**",f"- Duration: {execution['duration_seconds']} seconds","","## Safety boundary","","- Data classification: SYNTHETIC","- External side effects: false","- Secrets used: false","- This report is not an approval, identity proof, or production audit record.","","## Evidence","","| Evidence ID | Name | Size (bytes) | SHA-256 |","|---|---|---:|---|"]
    for item in evidence_manifest: rows.append(f"| {_safe_cell(item['evidence_id'])} | {_safe_cell(item['name'])} | {item['size_bytes']} | {item['sha256']} |")
    rows.extend(["","## Integrity binding","",f"- Canonical event SHA-256: {manifest['event_sha256']}",f"- Manifest SHA-256: {hashlib.sha256(manifest_bytes).hexdigest()}","","## Prototype limitations","","- No independent trusted timestamp or external checkpoint.","- No durable replay store, append-only ledger, or multi-actor approval.","- No production policy engine, authorization decision, or secret handling.","- Canonical JSON is deterministic for this Python prototype; it is not RFC 8785 JCS.",""])
    return {"event.json":event_bytes,"manifest.json":manifest_bytes,"report.md":"\n".join(rows).encode("utf-8")}
def write_outputs(event,output_dir:Path,generated_at=None):
    outputs=build_outputs(event,generated_at); output_dir.mkdir(parents=True,exist_ok=True); digests={}
    for name,raw in outputs.items():
        (output_dir/name).write_bytes(raw); digests[name]=hashlib.sha256(raw).hexdigest()
    return digests
def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--input",required=True,type=Path); parser.add_argument("--output-dir",required=True,type=Path); parser.add_argument("--generated-at"); args=parser.parse_args(argv)
    try: event=strict_loads(args.input.read_bytes()); digests=write_outputs(event,args.output_dir,args.generated_at)
    except (OSError,ContractError) as exc:
        print(f"BLOCKED: {exc}",file=sys.stderr); return 2
    for name,digest in sorted(digests.items()): print(f"{name} sha256={digest}")
    print(f"report_directory={args.output_dir}"); return 0
if __name__=="__main__": raise SystemExit(main())
