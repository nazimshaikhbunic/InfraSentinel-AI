"""T04 and JSON-only T03 boundary checks with fictional Northstar data."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from infrasentinel.json_v1 import MAX_BYTES, EvidenceError, dump_assessment, load_assessment
from infrasentinel.models import Assessment, Evaluation

EXAMPLE = Path(__file__).parent / "fixtures/synthetic/replication-v1.json"


@pytest.fixture
def bundle() -> dict:
    return json.loads(EXAMPLE.read_bytes())


def parse(bundle: dict) -> Assessment:
    return load_assessment(json.dumps(bundle).encode())


def test_v1_round_trip() -> None:
    capture = load_assessment(EXAMPLE.read_bytes())
    saved = dump_assessment(capture)
    assert load_assessment(saved) == capture
    assert json.loads(saved)["schemaVersion"] == 1
    assert capture.systems[0].fqdn == "hq-dc01.northstar.example"
    assert capture.expected_scope[0].relation.source_key == "hq"
    assert capture.expected_scope[0].relation.destination_key == "branch"
    assert capture.expected_scope[0].relation.partition == "dc=northstar,dc=example"
    assert capture.statuses[0].state == "collected"
    item = capture.evidence[0]
    assert item.value.error_code == 8524 and item.value.outcome == "failure"
    assert item.observed_at.utc == datetime(2026, 1, 1, 10, tzinfo=UTC)
    assert item.observed_at.original_offset == "+05:30"
    assert item.observed_at == capture.collected_from
    assert (item.evidence_id, item.status_ref, item.locator) == ("B1", "s1", "row-1")
    assert not {"checks", "findings"} & json.loads(saved).keys()


@pytest.mark.parametrize("version", [None, True, "1", 1.0, 0, 2])
def test_version(bundle: dict, version: object) -> None:
    bundle["schemaVersion"] = version
    with pytest.raises(EvidenceError):
        parse(bundle)


@pytest.mark.parametrize("field", [
    "schemaVersion", "assessmentId", "origin", "environmentKey", "ruleSetVersion",
    "collectedFrom", "systems", "expectedScope", "statuses", "evidence",
])
def test_required_fields(bundle: dict, field: str) -> None:
    del bundle[field]
    with pytest.raises(EvidenceError):
        parse(bundle)


@pytest.mark.parametrize("bad", [
    b"", b"\xff", b"[]", b'{"schemaVersion":1', b'{"x":NaN}', b"1e1000",
    b'{"a":{"b":0,"\\u0062":1}}', b'{"schemaVersion":2,"schemaVersion":1}',
    b'{"x":' + b"[" * 12 + b"]" * 12 + b"}", b'{"x":"\\ud800"}',
    b'{"schemaVersion":1,"x":' + b"9" * 5000 + b"}",
])
def test_malformed_or_unsupported(bad: bytes) -> None:
    with pytest.raises(EvidenceError):
        load_assessment(bad)


def test_resource_limits(bundle: dict) -> None:
    with pytest.raises(EvidenceError, match="5 MiB"):
        load_assessment(b" " * (MAX_BYTES + 1))
    bundle["evidence"][0]["source"] = "x" * 513
    with pytest.raises(EvidenceError, match="512"):
        parse(bundle)
    bundle["evidence"] = [bundle["evidence"][0] | {"source": "fixture", "evidenceId": f"B{i}"}
                          for i in range(5000)]
    assert len(parse(bundle).evidence) == 5000
    bundle["evidence"].append({})
    with pytest.raises(EvidenceError, match="5,000"):
        parse(bundle)


@pytest.mark.parametrize("section", ["systems", "expectedScope", "statuses", "evidence"])
def test_duplicate_identifiers(bundle: dict, section: str) -> None:
    bundle[section].append(bundle[section][0])
    with pytest.raises(EvidenceError):
        parse(bundle)


@pytest.mark.parametrize(("section", "change"), [
    ("systems", {"environmentKey": "other.example"}),
    ("systems", {"fqdn": "BRANCH-dc01.northstar.EXAMPLE."}),
    ("systems", {"role": "server"}),
    ("systems", {"addresses": ["not-an-ip"]}),
    ("systems", {"addresses": ["2001:db8::1", "2001:db8:0:0:0:0:0:1"]}),
    ("expectedScope", {"targetKey": "hq"}),
    ("statuses", {"scopeKey": "missing"}),
    ("statuses", {"targetKey": "hq"}),
    ("statuses", {"checkId": "ptr"}),
    ("statuses", {"state": "pass"}),
    ("statuses", {"completeness": "none"}),
    ("evidence", {"statusRef": "s2"}),
    ("evidence", {"systemKey": "hq"}),
    ("evidence", {"kind": "netlogon", "value": True}),
    ("evidence", {"kind": "unsupported"}),
    ("evidence", {"value": {"outcome": "success", "errorCode": 8524}}),
    ("evidence", {"value": {"outcome": "failure", "errorCode": True}}),
    ("evidence", {"value": {"errorCode": 0}}),
    ("evidence", {"value": None}),
    ("evidence", {"locator": "../row"}),
    ("evidence", {"observedAt": None}),
])
def test_invalid_records(bundle: dict, section: str, change: dict) -> None:
    bundle[section][0].update(change)
    with pytest.raises(EvidenceError):
        parse(bundle)


def test_conflicting_stable_identity(bundle: dict) -> None:
    bundle["systems"][1]["stableDirectoryId"] = bundle["systems"][0]["stableDirectoryId"]
    with pytest.raises(EvidenceError):
        parse(bundle)


@pytest.mark.parametrize("change", [
    {"sourceKey": "absent"}, {"sourceKey": "branch"}, {"direction": "outbound"},
    {"destinationKey": "hq"},
])
def test_invalid_relationship(bundle: dict, change: dict) -> None:
    bundle["expectedScope"][0]["relation"].update(change)
    with pytest.raises(EvidenceError):
        parse(bundle)


@pytest.mark.parametrize("change", [
    {"mode": "live"}, {"origin": "operational"}, {"environmentSource": "operator"},
    {"mode": "import"}, {"origin": "unknown"}, {"statuses": []}, {"evidence": []},
    {"assessmentId": "../../capture"}, {"collectedTo": "2026-01-01T09:59Z"},
    {"mode": "import", "importedAt": "2026-01-01T10:02Z"},
])
def test_invalid_assessment(bundle: dict, change: dict) -> None:
    with pytest.raises(EvidenceError):
        parse(bundle | change)


@pytest.mark.parametrize("value", [
    "2026-01-01T10:00", "2026-01-01", "2026-01-01T10:00-00:00",
    "2026-01-01T10:00+01:60", "2026-02-30T10:00Z", "0001-01-01T00:00+01:00",
    "2026-01-01T10:04Z", 0, {"utc": "2026-01-01T11:00+01:00", "originalOffset": "+01:00"},
])
def test_invalid_observation_time(bundle: dict, value: object) -> None:
    bundle["evidence"][0]["observedAt"] = value
    with pytest.raises(EvidenceError):
        parse(bundle)


def test_historical_source_time_is_distinct_from_attempt(bundle: dict) -> None:
    bundle["evidence"][0]["observedAt"] = "2025-12-31T20:00-04:00"
    assert parse(bundle).evidence[0].observed_at.utc == datetime(2026, 1, 1, tzinfo=UTC)
    bundle["statuses"][0]["attemptedAt"] = "2025-12-31T20:00-04:00"
    with pytest.raises(EvidenceError):
        parse(bundle)


@pytest.mark.parametrize("field", [
    "checks", "findings", "rules", "verdict", "instructions", "path", "secret-field",
])
def test_untrusted_fields_are_private(bundle: dict, field: str) -> None:
    for container in (bundle, bundle["evidence"][0], bundle["evidence"][0]["value"]):
        container[field] = "private-example"
        with pytest.raises(EvidenceError) as error:
            parse(bundle)
        assert "private-example" not in str(error.value)
        assert "secret-field" not in str(error.value)
        del container[field]


def add_scope(bundle: dict, kind: str, context: dict | None = None) -> None:
    keys = {"scopeKey": "extra", "targetKey": "hq", "checkId": kind}
    bundle["expectedScope"].append(keys | {"context": context})
    bundle["statuses"].append(bundle["statuses"][0] | keys | {"statusId": "s2"})
    bundle["evidence"].append(bundle["evidence"][0] | {
        "evidenceId": "B2", "systemKey": "hq", "statusRef": "s2", "kind": kind, "value": True,
    })


PTR = {
    "queryType": "PTR", "query": "192.0.2.20", "resolver": "192.0.2.53",
    "vantage": "branch-dc01.northstar.example", "expectedName": "HQ-DC01.northstar.example.",
    "zone": "2.0.192.in-addr.arpa", "zoneCovered": True,
}


@pytest.mark.parametrize("state", ["timeout", "denied", "unavailable", "skipped", "error"])
def test_unavailable_is_no_observation(bundle: dict, state: str) -> None:
    add_scope(bundle, "ptr", PTR)
    bundle["statuses"][1].update(state=state, completeness="none", reason="No response",
                                 attemptedAt=None if state == "skipped" else "2026-01-01T10:02Z")
    bundle["evidence"][1]["value"] = {"response": "nxdomain", "answers": []}
    with pytest.raises(EvidenceError):
        parse(bundle)
    bundle["evidence"].pop()
    capture = parse(bundle)
    assert capture.statuses[1].state == state
    assert capture.expected_scope[1].context.query == "192.0.2.20"
    assert [e.kind for e in capture.evidence] == ["replication"]


@pytest.mark.parametrize("kind", ["advertising", "sysvol", "netlogon"])
def test_readiness_and_unknown(bundle: dict, kind: str) -> None:
    add_scope(bundle, kind)
    for value in (True, False):
        bundle["evidence"][1]["value"] = value
        assert parse(bundle).evidence[1].value is value
    bundle["statuses"][1].update(state="partial", completeness="partial", reason="Truncated")
    bundle["evidence"][1].update(quality="unknown", value=None, reason="Missing", observedAt=None)
    capture = parse(bundle)
    assert load_assessment(dump_assessment(capture)) == capture
    assert capture.evidence[1].value is None
    assert capture.evidence[0].value.error_code == 8524
    del bundle["evidence"][1]["reason"]
    with pytest.raises(EvidenceError):
        parse(bundle)


@pytest.mark.parametrize(("kind", "query_type", "query", "answer"), [
    ("forward", "A", "HQ-DC01.northstar.example.", "192.0.2.20"),
    ("forward", "AAAA", "hq-dc01.northstar.example", "2001:db8::20"),
    ("alias", "CNAME", "partner._msdcs.northstar.example", "hq-dc01.northstar.example"),
    ("ptr", "PTR", "192.0.2.20", "hq-dc01.northstar.example"),
])
def test_dns_context(bundle: dict, kind: str, query_type: str, query: str, answer: str) -> None:
    context = {"queryType": query_type, "query": query, "vantage": PTR["vantage"],
               "resolver": PTR["resolver"]} if kind != "ptr" else PTR.copy()
    add_scope(bundle, kind, context)
    bundle["evidence"][1]["value"] = {"response": "answer", "answers": [answer]}
    assert parse(bundle).evidence[1].value.answers == (answer,)
    bundle["evidence"][1]["value"]["answers"] = ["other.example" if kind == "forward" else "192.0.2.1"]
    with pytest.raises(EvidenceError):
        parse(bundle)
    bundle["evidence"][1]["value"] = {"response": "nodata", "answers": []}
    assert parse(bundle).evidence[1].value.response == "nodata"
    context["queryType"] = "PTR" if kind != "ptr" else "A"
    with pytest.raises(EvidenceError):
        parse(bundle)


def test_ptr_requires_selected_address(bundle: dict) -> None:
    add_scope(bundle, "ptr", PTR | {"query": "192.0.2.21"})
    bundle["evidence"][1]["value"] = {"response": "nxdomain", "answers": []}
    with pytest.raises(EvidenceError):
        parse(bundle)


def test_unrelated_zone_cannot_claim_coverage(bundle: dict) -> None:
    add_scope(bundle, "ptr", PTR | {"zone": "20.0.192.in-addr.arpa"})
    bundle["evidence"][1]["value"] = {"response": "nodata", "answers": []}
    with pytest.raises(EvidenceError, match="zone does not cover"):
        parse(bundle)


def test_partial_collection_cannot_support_pass(bundle: dict) -> None:
    bundle["statuses"][0].update(state="partial", completeness="partial", reason="Truncated")
    bundle["evidence"][0]["value"] = {"outcome": "success"}
    capture = parse(bundle)
    result = Evaluation.model_validate({
        "assessmentId": capture.assessment_id, "evaluatorVersion": "example-1", "findings": [],
        "checks": [{"ruleId": "r1", "version": "example-1", "evidenceIds": ["B1"],
                    "scopeKey": "inbound", "state": "pass", "reason": "Synthetic example"}],
    })
    with pytest.raises(ValueError, match="complete collection"):
        result.validate_references(capture)


def test_local_result_references(bundle: dict) -> None:
    add_scope(bundle, "sysvol")
    capture = parse(bundle)
    rule = {"ruleId": "r1", "version": "example-1", "evidenceIds": ["B1"]}
    check = rule | {"scopeKey": "inbound", "state": "fail", "reason": "Synthetic example"}
    finding = rule | {
        "findingId": "f1", "affectedKeys": ["branch"], "severity": "warning",
        "classification": "observation", "observedFacts": ["8524"], "limitations": [],
        "recommendationIds": [],
    }
    fields = {"assessmentId": capture.assessment_id, "evaluatorVersion": "example-1",
              "checks": [check], "findings": [finding]}
    Evaluation.model_validate(fields).validate_references(capture)
    for change in [
        {"assessmentId": capture.systems[0].stable_directory_id},
        {"checks": [check | {"evidenceIds": ["B2"]}]},
        {"findings": [finding | {"evidenceIds": ["absent"]}]},
        {"findings": [finding | {"affectedKeys": ["other"]}]},
    ]:
        with pytest.raises(ValueError):
            Evaluation.model_validate(fields | change).validate_references(capture)
