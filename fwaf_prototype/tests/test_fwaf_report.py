import copy, hashlib, json, tempfile, unittest
from pathlib import Path
from fwaf_prototype.fwaf_report import ContractError, build_outputs, canonical_json, strict_loads, validate_event, write_outputs
FIXTURE=Path(__file__).parents[1]/"fixtures"/"synthetic_run.json"
def fixture(): return strict_loads(FIXTURE.read_bytes())
class ReportingContractTests(unittest.TestCase):
    def test_01_valid_synthetic_event_is_accepted(self): validate_event(fixture())
    def test_02_canonical_json_is_stable_across_key_order(self): self.assertEqual(canonical_json({"b":2,"a":1}),canonical_json({"a":1,"b":2}))
    def test_03_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(ContractError): strict_loads(b'{"schema_version":"0.1","schema_version":"0.2"}')
    def test_04_non_finite_numbers_are_rejected(self):
        with self.assertRaises(ContractError): strict_loads(b'{"value":NaN}')
    def test_05_invalid_utf8_is_rejected(self):
        with self.assertRaises(ContractError): strict_loads(bytes([123,34,120,34,58,34,255,34,125]))
    def test_06_unknown_top_level_field_is_rejected(self):
        event=fixture(); event["unexpected"]=True
        with self.assertRaises(ContractError): validate_event(event)
    def test_07_non_synthetic_data_is_rejected(self):
        event=fixture(); event["boundary"]["data_classification"]="CONFIDENTIAL"
        with self.assertRaises(ContractError): validate_event(event)
    def test_08_secret_use_is_rejected(self):
        event=fixture(); event["boundary"]["secrets_used"]=True
        with self.assertRaises(ContractError): validate_event(event)
    def test_09_external_side_effects_are_rejected(self):
        event=fixture(); event["boundary"]["external_side_effects"]=True
        with self.assertRaises(ContractError): validate_event(event)
    def test_10_denied_policy_cannot_pass(self):
        event=fixture(); event["policy"]["decision"]="DENY"
        with self.assertRaises(ContractError): validate_event(event)
    def test_11_duplicate_evidence_ids_are_rejected(self):
        event=fixture(); event["evidence"].append(copy.deepcopy(event["evidence"][0]))
        with self.assertRaises(ContractError): validate_event(event)
    def test_12_evidence_manifest_hash_matches_exact_utf8_bytes(self):
        event=fixture(); manifest=json.loads(build_outputs(event,"2026-12-29T12:01:00Z")["manifest.json"]); raw=event["evidence"][0]["content"].encode("utf-8")
        self.assertEqual(manifest["evidence"][0]["sha256"],hashlib.sha256(raw).hexdigest()); self.assertEqual(manifest["evidence"][0]["size_bytes"],len(raw))
    def test_13_event_digest_binds_canonical_event_bytes(self):
        outputs=build_outputs(fixture(),"2026-12-29T12:01:00Z"); manifest=json.loads(outputs["manifest.json"])
        self.assertEqual(manifest["event_sha256"],hashlib.sha256(outputs["event.json"]).hexdigest())
    def test_14_report_contains_outcome_and_safety_boundary(self):
        report=build_outputs(fixture(),"2026-12-29T12:01:00Z")["report.md"].decode()
        self.assertIn("Outcome: **PASS**",report); self.assertIn("Secrets used: false",report); self.assertIn("not an approval",report)
    def test_15_file_writer_creates_exactly_three_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            digests=write_outputs(fixture(),Path(tmp),"2026-12-29T12:01:00Z")
            self.assertEqual(set(digests),{"event.json","manifest.json","report.md"}); self.assertEqual({p.name for p in Path(tmp).iterdir()},set(digests))
    def test_16_invalid_timestamp_is_rejected(self):
        event=fixture(); event["occurred_at"]="2026-12-29T12:00:00+00:00"
        with self.assertRaises(ContractError): validate_event(event)
    def test_17_duration_boolean_is_rejected_as_integer(self):
        event=fixture(); event["execution"]["duration_seconds"]=True
        with self.assertRaises(ContractError): validate_event(event)
    def test_18_report_generation_is_deterministic_for_fixed_time(self):
        event=fixture(); self.assertEqual(build_outputs(event,"2026-12-29T12:01:00Z"),build_outputs(event,"2026-12-29T12:01:00Z"))
    def test_19_oversized_input_is_rejected(self):
        with self.assertRaises(ContractError):
            strict_loads(b" " * 65537)

    def test_20_nested_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(ContractError):
            strict_loads(b'{"outer":{"x":1,"x":2}}')

    def test_21_non_string_outcome_is_rejected_cleanly(self):
        event=fixture(); event["execution"]["outcome"]=[]
        with self.assertRaises(ContractError): validate_event(event)

    def test_22_duration_mismatch_is_rejected(self):
        event=fixture(); event["execution"]["duration_seconds"]=4
        with self.assertRaises(ContractError): validate_event(event)

if __name__=="__main__": unittest.main()
