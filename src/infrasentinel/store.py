"""Per-user, write-once assessment files. No caller-supplied storage paths."""

import os
import sys
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID, uuid4

from .json_v1 import MAX_BYTES, EvidenceError, dump_assessment, load_assessment
from .models import Assessment, Origin


class StorageError(Exception):
    """Local storage failure, without sensitive filesystem details."""


def _directory(origin: Origin) -> Path:
    if origin not in ("synthetic", "operational"):
        raise StorageError("Invalid storage namespace.")
    base = Path(os.environ.get("LOCALAPPDATA", ""))
    if not base.is_absolute() or base.drive.startswith("\\\\"):
        raise StorageError("A local user data directory is required.")
    directory = base / "InfraSentinel-AI" / "snapshots" / "v1" / origin
    for path in (directory, *directory.parents):
        if path.is_symlink() or path.is_junction():
            raise StorageError("Linked storage locations are unsupported.")
    resolved = directory.resolve()
    excluded = [Path(sys.executable).resolve().parent]
    if not getattr(sys, "frozen", False):
        excluded.append(Path(__file__).resolve().parents[2])
    if any(resolved.is_relative_to(folder) for folder in excluded):
        raise StorageError("Choose a local data location outside the application.")
    return resolved


def _publish(directory: Path, assessment_id: str, data: bytes) -> None:
    destination = directory / f"{assessment_id}.json"
    directory.mkdir(parents=True, exist_ok=True)
    temp = NamedTemporaryFile(dir=directory, suffix=".tmp", delete=False)
    try:
        with temp:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
        # Windows rename fails atomically on collision. POSIX rename overwrites.
        if os.name == "nt":
            os.rename(temp.name, destination)
        else:
            os.link(temp.name, destination)
    finally:
        with suppress(OSError):
            os.unlink(temp.name)


def _save(source: Assessment, *, imported: bool) -> Assessment:
    local_id = str(uuid4())
    if local_id in (source.assessment_id, source.source_assessment_id):
        raise StorageError("Assessment ID collision. Retry the save.")
    fields = source.model_dump(mode="json", by_alias=True)
    fields["assessmentId"] = local_id
    if imported or source.mode == "import":
        fields.update(
            mode="import", sourceMode=source.source_mode or source.mode,
            sourceAssessmentId=source.source_assessment_id or source.assessment_id,
            importedAt=datetime.now(UTC).isoformat(),
        )
    try:
        snapshot = Assessment.model_validate(fields)
    except ValueError:
        raise EvidenceError("Cannot save assessment. Check collection times and provenance.") from None
    data = dump_assessment(snapshot)
    # The normalized file must satisfy the same resource limits as the input.
    load_assessment(data)
    try:
        _publish(_directory(snapshot.origin), local_id, data)
    except FileExistsError:
        raise StorageError("Assessment already exists. Retry with a new ID.") from None
    except OSError:
        raise StorageError("Cannot save assessment. Check local permissions and space.") from None
    return snapshot


def save_assessment(capture: Assessment) -> Assessment:
    """Save an application capture. Use import_assessment for untrusted bytes."""
    return _save(capture, imported=False)


def import_assessment(data: bytes) -> Assessment:
    """Assign local import metadata without refreshing source evidence."""
    return _save(load_assessment(data), imported=True)


def reopen_assessment(origin: Origin, assessment_id: str) -> Assessment:
    try:
        if not isinstance(assessment_id, str) or len(assessment_id) != 36:
            raise ValueError
        identifier = UUID(assessment_id)
        if identifier.version != 4 or str(identifier) != assessment_id:
            raise ValueError
    except ValueError:
        raise StorageError("Invalid local assessment ID.") from None
    try:
        path = _directory(origin) / f"{assessment_id}.json"
        if path.is_symlink() or path.is_junction():
            raise StorageError("Linked snapshots are unsupported.")
        with path.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
    except FileNotFoundError:
        raise StorageError("Assessment not found in this namespace.") from None
    except OSError:
        raise StorageError("Cannot read assessment. Check local permissions.") from None
    snapshot = load_assessment(data)
    if (snapshot.origin, snapshot.assessment_id) != (origin, assessment_id):
        raise StorageError("Assessment identity or origin does not match storage.")
    return snapshot
