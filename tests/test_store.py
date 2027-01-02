"""T04 persistence checks. Only temporary directories and synthetic data."""

import json
import sys
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID, uuid4

import pytest

from infrasentinel import store
from infrasentinel.json_v1 import MAX_BYTES, EvidenceError, dump_assessment, load_assessment
from infrasentinel.models import Assessment
from infrasentinel.store import StorageError, import_assessment, reopen_assessment, save_assessment

EXAMPLE = Path(__file__).parent / "fixtures/synthetic/replication-v1.json"


@pytest.fixture(autouse=True)
def root(monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    with TemporaryDirectory() as directory:
        base = Path(directory).resolve()
        assert not base.is_relative_to(EXAMPLE.resolve().parents[3])
        monkeypatch.setenv("LOCALAPPDATA", str(base))
        yield base / "InfraSentinel-AI/snapshots/v1"


def location(root: Path, snapshot: Assessment) -> Path:
    return root / snapshot.origin / f"{snapshot.assessment_id}.json"


def test_two_independent_snapshots(root: Path) -> None:
    original = load_assessment(EXAMPLE.read_bytes())
    before = save_assessment(original)
    later = json.loads(EXAMPLE.read_bytes())
    later.update(collectedFrom="2026-01-01T11:00Z", collectedTo="2026-01-01T11:03Z")
    later["statuses"][0]["attemptedAt"] = "2026-01-01T11:01Z"
    later["evidence"][0].update(observedAt="2026-01-01T11:00Z", value={"outcome": "success"})
    after = save_assessment(load_assessment(json.dumps(later).encode()))
    assert len({original.assessment_id, before.assessment_id, after.assessment_id}) == 3
    for snapshot in (before, after):
        assert location(root, snapshot).read_bytes() == dump_assessment(snapshot)
        restored = reopen_assessment("synthetic", snapshot.assessment_id)
        assert restored == snapshot
        assert restored.systems == original.systems
        assert restored.expected_scope == original.expected_scope
        assert restored.evidence[0].status_ref == restored.statuses[0].status_id
    assert before.evidence[0].value.error_code == 8524
    assert after.evidence[0].value.outcome == "success"
    assert before.evidence[0].observed_at.utc < after.evidence[0].observed_at.utc


def test_reimport_preserves_original_source_and_missing_data(root: Path) -> None:
    bundle = json.loads(EXAMPLE.read_bytes())
    bundle["statuses"][0].update(state="partial", completeness="partial", reason="Truncated")
    bundle["expectedScope"].append({"scopeKey": "share", "targetKey": "hq", "checkId": "sysvol"})
    bundle["statuses"].append({
        "scopeKey": "share", "targetKey": "hq", "checkId": "sysvol", "tool": "fixture",
        "statusId": "s2", "state": "denied", "completeness": "none",
        "attemptedAt": None, "reason": "Access denied",
    })
    source = load_assessment(json.dumps(bundle).encode())
    first = import_assessment(dump_assessment(source))
    second = import_assessment(location(root, first).read_bytes())
    assert len({source.assessment_id, first.assessment_id, second.assessment_id}) == 3
    for snapshot in (first, second):
        restored = reopen_assessment("synthetic", snapshot.assessment_id)
        assert restored.mode == "import" and restored.origin == "synthetic"
        assert restored.source_mode == "demo" and restored.imported_at is not None
        assert restored.source_assessment_id == source.assessment_id
        assert restored.environment_key == source.environment_key
        assert restored.rule_set_version == source.rule_set_version
        assert restored.collected_from == source.collected_from
        assert restored.collected_to == source.collected_to
        assert restored.statuses == source.statuses
        assert restored.evidence == source.evidence


def test_separate_namespaces(root: Path) -> None:
    # Exercise the operational label with the same fictional Northstar facts.
    example = json.loads(EXAMPLE.read_bytes())
    example.update(origin="operational", environmentSource="operator", mode="live")
    operational = import_assessment(json.dumps(example).encode())
    synthetic = import_assessment(EXAMPLE.read_bytes())
    for current, other in [(synthetic, operational), (operational, synthetic)]:
        assert reopen_assessment(current.origin, current.assessment_id) == current
        with pytest.raises(StorageError, match="not found"):
            reopen_assessment(other.origin, current.assessment_id)
    location(root, operational).write_bytes(dump_assessment(synthetic))
    with pytest.raises(StorageError, match="identity or origin"):
        reopen_assessment("operational", operational.assessment_id)


@pytest.mark.parametrize("stage", ["flush", "publish"])
def test_interrupted_write(root: Path, monkeypatch: pytest.MonkeyPatch, stage: str) -> None:
    source = load_assessment(EXAMPLE.read_bytes())
    before = save_assessment(source)
    path = location(root, before)
    contents = path.read_bytes()

    def interrupt(*args: object) -> None:
        assert len(list(path.parent.glob("*.tmp"))) == 1
        raise OSError("private-local-detail")

    publication = "rename" if store.os.name == "nt" else "link"
    with monkeypatch.context() as patch:
        patch.setattr(store.os, "fsync" if stage == "flush" else publication, interrupt)
        with pytest.raises(StorageError) as error:
            save_assessment(source)
        assert "private-local-detail" not in str(error.value)
    assert list(path.parent.iterdir()) == [path]
    assert path.read_bytes() == contents
    assert reopen_assessment(before.origin, before.assessment_id) == before


def test_collision_never_replaces(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    before = import_assessment(EXAMPLE.read_bytes())
    monkeypatch.setattr(store, "uuid4", lambda: UUID(before.assessment_id))
    with pytest.raises(StorageError, match="already exists"):
        save_assessment(load_assessment(EXAMPLE.read_bytes()))
    assert reopen_assessment("synthetic", before.assessment_id) == before
    assert list(location(root, before).parent.iterdir()) == [location(root, before)]


@pytest.mark.parametrize("identifier", [
    "", "../outside", "..\\outside", "C:\\example", "CON", str(uuid4()) + ".json",
    uuid4().hex, "00000000-0000-4000-8000-00000000000A", str(UUID(int=0)),
])
def test_invalid_storage_identifier(root: Path, identifier: str) -> None:
    with pytest.raises(StorageError, match="Invalid local"):
        reopen_assessment("synthetic", identifier)
    assert not root.exists()


def test_invalid_namespace_and_missing(root: Path) -> None:
    with pytest.raises(StorageError, match="Invalid storage"):
        reopen_assessment("../other", str(uuid4()))
    with pytest.raises(StorageError, match="not found") as error:
        reopen_assessment("synthetic", str(uuid4()))
    assert str(root) not in str(error.value)
    assert not root.exists()


def test_revalidate_on_read(root: Path) -> None:
    snapshot = import_assessment(EXAMPLE.read_bytes())
    path = location(root, snapshot)
    fields = json.loads(path.read_bytes())
    for change in [{"findings": []}, {"schemaVersion": 2}, {"systems": []}]:
        path.write_text(json.dumps(fields | change), encoding="utf-8")
        with pytest.raises(EvidenceError):
            reopen_assessment("synthetic", snapshot.assessment_id)
    for data in (b"{invalid", b" " * (MAX_BYTES + 1)):
        path.write_bytes(data)
        with pytest.raises(EvidenceError):
            reopen_assessment("synthetic", snapshot.assessment_id)


def test_reject_invalid_storage_roots(monkeypatch: pytest.MonkeyPatch) -> None:
    for base in ("", "relative", r"\\invalid.example\share", str(EXAMPLE.resolve().parents[3]),
                 str(Path(sys.executable).parent)):
        monkeypatch.setenv("LOCALAPPDATA", base)
        with pytest.raises(StorageError):
            store._directory("synthetic")


def test_reject_supplied_path_before_writing(root: Path) -> None:
    bundle = json.loads(EXAMPLE.read_bytes())
    bundle["path"] = "../outside.json"
    with pytest.raises(EvidenceError):
        import_assessment(json.dumps(bundle).encode())
    assert not root.exists()
