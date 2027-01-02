"""JSON v1 facts and separate, application-only evaluation contracts."""

import re
from datetime import UTC, datetime
from ipaddress import ip_address
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import (
    AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, ValidationInfo,
    field_validator, model_validator,
)
from pydantic.alias_generators import to_camel

MAX_RECORDS = 5_000
Origin = Literal["synthetic", "operational"]
Mode = Literal["demo", "import", "live"]
Kind = Literal["replication", "forward", "alias", "ptr", "advertising", "sysvol", "netlogon"]
Key = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")]
Text = Annotated[str, StringConstraints(min_length=1, max_length=512, pattern=r"^[^\p{C}\s]([^\p{C}]*[^\p{C}\s])?$")]
type Records[T] = Annotated[tuple[T, ...], Field(strict=False, max_length=MAX_RECORDS)]


class Record(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, frozen=True, hide_input_in_errors=True,
        alias_generator=to_camel, serialize_by_alias=True,
    )


class ContractError(ValueError):
    """A fixed validation message without input text, safe for the JSON boundary."""


def _guid(value: str) -> str:
    identifier = UUID(value)
    if str(identifier) != value.lower() or identifier.int == 0:
        raise ValueError("Expected a nonzero dashed UUID")
    return value.lower()


def _dns_name(value: str, *, alias: bool = False) -> str:
    name = value.removesuffix(".").lower()
    labels = name.split(".")
    if not value.isascii() or len(name) > 253 or len(labels) < 2 or any(
        not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
        for label in labels if not (alias and label == "_msdcs")
    ) or labels[-1].isdigit():
        raise ValueError("Expected a fully qualified DNS name")
    return name


def _name(value: str) -> str:
    return _dns_name(value)


def _address(value: str) -> str:
    if "%" in value:
        raise ValueError("Scoped addresses are unsupported")
    return str(ip_address(value))


def _endpoint(value: str) -> str:
    try:
        return _address(value)
    except ValueError:
        return _name(value)


Guid = Annotated[str, AfterValidator(_guid)]
Name = Annotated[str, AfterValidator(_name)]
Address = Annotated[str, AfterValidator(_address)]
Endpoint = Annotated[str, AfterValidator(_endpoint)]

_TIME = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]{1,6})?)?"
    r"(?P<zone>Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


def _parse_time(value: str) -> datetime:
    match = _TIME.fullmatch(value)
    if not match or match["zone"] == "-00:00":
        raise ValueError("Expected an ISO timestamp with a known offset")
    try:
        return datetime.fromisoformat(value).astimezone(UTC)
    except OverflowError:
        raise ValueError("Time outside supported UTC range") from None


class Timestamp(Record):
    """Accept source ISO text or the normalized pair written to a snapshot."""

    utc: datetime
    original_offset: str = Field(pattern=r"^(Z|[+-]([01][0-9]|2[0-3]):[0-5][0-9])$")

    @model_validator(mode="before")
    @classmethod
    def normalize(cls, data: object) -> object:
        if isinstance(data, str):
            utc = _parse_time(data)
            return {"utc": utc, "originalOffset": "Z" if data.endswith("Z") else data[-6:]}
        if isinstance(data, dict):
            value = data.get("utc")
            if not isinstance(value, str) or not value.endswith("Z") or data.get("originalOffset") == "-00:00":
                raise ValueError("Expected UTC and the original offset")
            return {**data, "utc": _parse_time(value)}
        return data


def _unique[T](values: tuple[T, ...]) -> tuple[T, ...]:
    if len(set(values)) != len(values):
        raise ContractError("Duplicate identifier or value")
    return values


class System(Record):
    system_key: Key
    environment_key: Key
    stable_directory_id: Guid | None = None
    fqdn: Name
    role: Literal["dc", "server"]
    addresses: Annotated[Records[Address], AfterValidator(_unique)] = ()


class Relation(Record):
    source_key: Key
    destination_key: Key
    direction: Literal["inbound", "outbound"]
    partition: Text | None

    @field_validator("partition")
    @classmethod
    def normalize_partition(cls, value: str | None) -> str | None:
        # Normalize simple naming contexts only. Do not split escaped DN components.
        if value and re.fullmatch(r"(?i)(?:cn|dc)=[a-z0-9_.-]+(?:, *(?:cn|dc)=[a-z0-9_.-]+)*", value):
            return value.replace(" ", "").lower()
        return value


class Query(Record):
    query_type: Literal["A", "AAAA", "CNAME", "PTR"]
    query: str
    resolver: Endpoint | None
    vantage: Endpoint | None
    expected_name: Name | None = None
    zone: Name | None = None
    zone_covered: bool | None = None

    @field_validator("query")
    @classmethod
    def normalize_query(cls, value: str, info: ValidationInfo) -> str:
        kind = info.data.get("query_type")
        return _address(value) if kind == "PTR" else _dns_name(value, alias=kind == "CNAME")

    @model_validator(mode="after")
    def validate_query(self) -> Self:
        if self.zone_covered and not self.zone:
            raise ValueError("Zone coverage requires a zone")
        if self.zone_covered and self.zone:
            name = ip_address(self.query).reverse_pointer if self.query_type == "PTR" else self.query
            if name != self.zone and not name.endswith("." + self.zone):
                raise ContractError("Declared zone does not cover the query")
        return self


class Scope(Record):
    scope_key: Key
    target_key: Key
    check_id: Kind
    relation: Relation | None = None
    context: Query | None = None

    def validate_target(self, systems: dict[str, System]) -> None:
        target = systems.get(self.target_key)
        if target is None or (self.check_id in {"replication", "advertising", "sysvol", "netlogon"}
                              and target.role != "dc"):
            raise ContractError("Missing or incompatible scope target")
        if (self.check_id == "replication") != (self.relation is not None):
            raise ContractError("Only replication scopes require a relationship")
        if relation := self.relation:
            source, destination = relation.source_key, relation.destination_key
            expected = destination if relation.direction == "inbound" else source
            if (source == destination or expected != self.target_key
                    or any(k not in systems or systems[k].role != "dc" for k in (source, destination))):
                raise ContractError("Invalid replication partners or direction")
        query_types = {"forward": {"A", "AAAA"}, "alias": {"CNAME"}, "ptr": {"PTR"}}
        if self.context is None:
            if self.check_id in query_types:
                raise ContractError("Missing DNS context")
        elif self.context.query_type not in query_types.get(self.check_id, set()):
            raise ContractError("Incompatible DNS query type")
        elif self.check_id == "ptr" and self.context.query not in target.addresses:
            raise ContractError("PTR address outside selected scope")
        elif self.check_id == "forward" and self.context.query != target.fqdn:
            raise ContractError("Forward query does not match system")


class CollectionStatus(Record):
    status_id: Key
    scope_key: Key
    target_key: Key
    check_id: Kind
    attempted_at: Timestamp | None
    tool: Key
    state: Literal["collected", "partial", "unavailable", "denied", "timeout", "error", "skipped"]
    completeness: Literal["complete", "partial", "none"]
    reason: Text | None = None

    @model_validator(mode="after")
    def validate_coverage(self) -> Self:
        expected = {"collected": "complete", "partial": "partial"}.get(self.state, "none")
        if self.completeness != expected:
            raise ValueError("Conflicting collection state and completeness")
        if self.state == "collected":
            if self.attempted_at is None:
                raise ValueError("Complete collection needs an attempt time")
        elif not self.reason:
            raise ValueError("Incomplete collection needs a reason")
        if self.state == "skipped" and self.attempted_at is not None:
            raise ValueError("Skipped check cannot have an attempt time")
        return self


class Attempt(Record):
    outcome: Literal["success", "failure"]
    error_code: int | None = Field(default=None, ge=0, le=4_294_967_295)

    @model_validator(mode="after")
    def validate_code(self) -> Self:
        if self.error_code is not None and (self.error_code == 0) != (self.outcome == "success"):
            raise ValueError("Conflicting replication outcome and code")
        return self


class DnsResponse(Record):
    response: Literal["answer", "nxdomain", "nodata", "servfail", "refused"]
    answers: Records[Endpoint]

    @model_validator(mode="after")
    def validate_answers(self) -> Self:
        if bool(self.answers) != (self.response == "answer"):
            raise ValueError("Conflicting DNS response and answers")
        return self


class Observation(Record):
    evidence_id: Key
    system_key: Key
    status_ref: Key
    observed_at: Timestamp | None
    source: Key
    locator: Key
    quality: Literal["complete", "partial", "unknown"]
    reason: Text | None = None


class Replication(Observation):
    kind: Literal["replication"]
    value: Attempt | None


class Dns(Observation):
    kind: Literal["forward", "alias", "ptr"]
    value: DnsResponse | None

    def validate_answers(self, context: Query) -> None:
        if self.value:
            for answer in self.value.answers:
                if self.kind == "forward":
                    family = 4 if context.query_type == "A" else 6
                    if ip_address(answer).version != family:
                        raise ValueError("Address family differs from query")
                else:
                    _name(answer)


class Readiness(Observation):
    kind: Literal["advertising", "sysvol", "netlogon"]
    value: bool | None


Evidence = Annotated[Replication | Dns | Readiness, Field(discriminator="kind")]


class Assessment(Record):
    schema_version: Literal[1]
    assessment_id: Guid
    source_assessment_id: Guid | None = None
    environment_key: Key
    environment_source: Literal["forest", "operator", "synthetic"]
    origin: Origin
    mode: Mode
    source_mode: Mode | None = None
    collected_from: Timestamp
    collected_to: Timestamp
    imported_at: Timestamp | None
    rule_set_version: Key
    systems: Records[System] = Field(min_length=1)
    expected_scope: Records[Scope] = Field(min_length=1)
    statuses: Records[CollectionStatus]
    evidence: Records[Evidence]

    @field_validator("schema_version", mode="before")
    @classmethod
    def integer_version(cls, value: object) -> object:
        if type(value) is not int:
            raise ValueError("Expected integer schema version")
        return value

    @model_validator(mode="after")
    def validate_snapshot(self) -> Self:
        self._validate_provenance()
        systems = {s.system_key: s for s in self.systems}
        scopes = {s.scope_key: s for s in self.expected_scope}
        statuses = {s.status_id: s for s in self.statuses}
        if (len(systems) != len(self.systems) or len(scopes) != len(self.expected_scope)
                or len(statuses) != len(self.statuses)):
            raise ContractError("Duplicate system, scope or status identifier")
        _unique(tuple(s.fqdn for s in self.systems))
        _unique(tuple(s.stable_directory_id for s in self.systems if s.stable_directory_id))
        if any(s.environment_key != self.environment_key for s in self.systems):
            raise ContractError("Mixed environments")
        for scope in self.expected_scope:
            scope.validate_target(systems)
        self._validate_statuses(scopes)
        self._validate_evidence(statuses, scopes)
        return self

    def _validate_provenance(self) -> None:
        if (self.origin == "synthetic") != (self.environment_source == "synthetic"):
            raise ContractError("Environment provenance conflicts with origin")
        if (self.mode == "import") != (self.imported_at is not None):
            raise ContractError("Import time required only in import mode")
        if (self.source_mode is None) != (self.source_assessment_id is None):
            raise ContractError("Incomplete source identity")
        if self.source_mode and self.mode != "import":
            raise ContractError("Only imports carry a prior identity")
        mode = self.source_mode or self.mode
        if ((mode == "demo" and self.origin != "synthetic")
                or (mode == "live" and self.origin != "operational")):
            raise ContractError("Capture mode conflicts with origin")
        start, end = self.collected_from.utc, self.collected_to.utc
        if start > end or (self.imported_at and self.imported_at.utc < end):
            raise ContractError("Invalid collection or import chronology")

    def _validate_statuses(self, scopes: dict[str, Scope]) -> None:
        _unique(tuple(s.scope_key for s in self.statuses))
        _unique(tuple((s.target_key, s.check_id, s.relation, s.context) for s in self.expected_scope))
        if set(scopes) != {s.scope_key for s in self.statuses}:
            raise ContractError("Each expected scope needs a collection status")
        start, end = self.collected_from.utc, self.collected_to.utc
        for status in self.statuses:
            scope = scopes[status.scope_key]
            if (status.target_key, status.check_id) != (scope.target_key, scope.check_id):
                raise ContractError("Status does not match expected scope")
            if status.attempted_at and not start <= status.attempted_at.utc <= end:
                raise ContractError("Attempt outside collection interval")

    def _validate_evidence(self, statuses: dict[str, CollectionStatus], scopes: dict[str, Scope]) -> None:
        _unique(tuple(e.evidence_id for e in self.evidence))
        observed = set()
        for item in self.evidence:
            status = statuses.get(item.status_ref)
            if not status or (status.target_key, status.check_id) != (item.system_key, item.kind):
                raise ContractError("Missing or mixed evidence reference")
            if status.completeness == "none":
                raise ContractError("Unsuccessful collection cannot supply observations")
            if (item.value is None) != (item.quality == "unknown"):
                raise ContractError("Unknown evidence requires an explicit null value")
            if item.quality == "complete":
                if not item.observed_at:
                    raise ContractError("Complete observation needs a source time")
            elif not item.reason or status.state != "partial":
                raise ContractError("Incomplete evidence needs a reason and partial status")
            if item.observed_at and item.observed_at.utc > self.collected_to.utc:
                raise ContractError("Observation later than collection")
            scope = scopes[status.scope_key]
            if isinstance(item, Dns) and scope.context:
                item.validate_answers(scope.context)
            observed.add(item.status_ref)
        if any(s.state == "collected" and s.status_id not in observed for s in self.statuses):
            raise ValueError("Collected status without observations")


class Check(Record):
    rule_id: Key
    version: Key
    scope_key: Key
    state: Literal["pass", "fail", "unknown", "excluded"]
    evidence_ids: Records[Key]
    reason: Text


class Finding(Record):
    finding_id: Key
    rule_id: Key
    version: Key
    affected_keys: Records[Key] = Field(min_length=1)
    severity: Key
    classification: Key
    observed_facts: Records[Text] = Field(min_length=1)
    evidence_ids: Records[Key] = Field(min_length=1)
    hypothesis: Text | None = None
    limitations: Records[Text]
    recommendation_ids: Records[Key]


class Evaluation(Record):
    """Bound locally to one assessment. Never part of the observation format."""

    assessment_id: Guid
    evaluator_version: Key
    checks: Records[Check]
    findings: Records[Finding]

    def validate_references(self, assessment: Assessment) -> None:
        if self.assessment_id != assessment.assessment_id:
            raise ValueError("Evaluation belongs to another assessment")
        statuses = {s.status_id: s for s in assessment.statuses}
        evidence = {e.evidence_id: statuses[e.status_ref].scope_key for e in assessment.evidence}
        scopes = {s.scope_key: s for s in assessment.statuses}
        known = {e.evidence_id for e in assessment.evidence if e.quality != "unknown"}
        systems = {s.system_key for s in assessment.systems}
        _unique(tuple(f.finding_id for f in self.findings))
        _unique(tuple((c.rule_id, c.version, c.scope_key) for c in self.checks))
        for check in self.checks:
            if check.scope_key not in scopes or any(
                evidence.get(key) != check.scope_key for key in _unique(check.evidence_ids)
            ):
                raise ValueError("Invalid check reference")
            if check.state in ("pass", "fail") and not known.intersection(check.evidence_ids):
                raise ValueError("Missing check evidence")
            if check.state == "pass" and scopes[check.scope_key].completeness != "complete":
                raise ValueError("Pass requires complete collection")
        for finding in self.findings:
            if not (set(_unique(finding.affected_keys)) <= systems
                    and set(_unique(finding.evidence_ids)) <= evidence.keys()):
                raise ValueError("Invalid finding reference")
