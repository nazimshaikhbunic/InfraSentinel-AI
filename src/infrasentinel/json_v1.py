"""Bounded, data-only JSON boundary shared by imports and local reads."""

import json
import re
from typing import NoReturn

from pydantic import ValidationError

from .models import MAX_RECORDS, Assessment, ContractError

MAX_BYTES = 5 * 1024 * 1024
MAX_DEPTH = 12
MAX_STRING = 512


class EvidenceError(ValueError):
    """Safe for display. Never include source strings or decoder diagnostics."""


def _check_structure(text: str) -> None:
    # Bound depth and container expansion before allocating JSON or validation trees.
    depth = 0
    in_string = False
    separators = 0
    for token in re.finditer(r'\\.|["{}\[\],:]', text):
        char = token[0]
        if char == '"':
            in_string = not in_string
        elif not in_string:
            if char in "{[":
                depth += 1
                if depth > MAX_DEPTH:
                    raise EvidenceError("JSON exceeds 12 nesting levels.")
            elif char in "}]":
                depth -= 1
                if depth < 0:
                    raise EvidenceError("Malformed JSON structure.")
            else:
                separators += 1
                if separators > 500_000:
                    raise EvidenceError("Too many JSON entries. Reduce the assessment scope.")


def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    if len(pairs) > 32:
        raise EvidenceError("Too many properties in a v1 object.")
    result = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceError("Duplicate JSON property.")
        if len(key) > MAX_STRING or (isinstance(value, str) and len(value) > MAX_STRING):
            raise EvidenceError("JSON text exceeds 512 characters.")
        if isinstance(value, list):
            if len(value) > MAX_RECORDS:
                raise EvidenceError("A list exceeds 5,000 entries.")
            if any(isinstance(item, str) and len(item) > MAX_STRING for item in value):
                raise EvidenceError("JSON text exceeds 512 characters.")
        result[key] = value
    return result


def _reject_number(_: str) -> NoReturn:
    raise EvidenceError("Only integer numbers are supported.")


def _validation_message(error: ValidationError) -> str:
    # Never interpolate unknown property names, discriminator text or validator inputs.
    first = error.errors(include_input=False, include_url=False)[0]
    reason = first.get("ctx", {}).get("error")
    if isinstance(reason, ContractError):
        return f"{reason}."
    location = first["loc"]
    if not location:
        return "Inconsistent assessment. Check IDs, references, coverage, origin and chronology."
    if location[0] not in {field.alias for field in Assessment.model_fields.values()}:
        return "Unsupported assessment field. Supply observations only."
    section = location[0]
    if len(location) > 1 and isinstance(location[1], int):
        section += f" entry {location[1] + 1}"
    if first["type"] == "extra_forbidden":
        return f"Unsupported field in {section}."
    return f"Invalid or missing data in {section}. Check the v1 format."


def load_assessment(data: bytes) -> Assessment:
    if not isinstance(data, bytes):
        raise EvidenceError("Expected UTF-8 JSON bytes.")
    if len(data) > MAX_BYTES:
        raise EvidenceError("Assessment exceeds 5 MiB.")
    try:
        text = data.decode("utf-8")
        _check_structure(text)
        payload = json.loads(text, object_pairs_hook=_object, parse_float=_reject_number,
                             parse_constant=_reject_number)
    except EvidenceError:
        raise
    except (ValueError, RecursionError):
        raise EvidenceError("Malformed JSON. Supply one UTF-8 object.") from None
    version = payload.get("schemaVersion") if isinstance(payload, dict) else None
    if type(version) is not int or version != 1:
        raise EvidenceError("Missing or unsupported schemaVersion. Expected integer 1.")
    try:
        return Assessment.model_validate(payload)
    except ValidationError as error:
        raise EvidenceError(_validation_message(error)) from None


def dump_assessment(snapshot: Assessment) -> bytes:
    data = snapshot.model_dump_json(by_alias=True, warnings="error").encode("utf-8")
    if len(data) > MAX_BYTES:
        raise EvidenceError("Normalized assessment exceeds 5 MiB.")
    return data
