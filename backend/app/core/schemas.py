"""Validation helpers for the shared JSON schemas that define the team contract."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

from app.config import get_settings

DESIGN = "design_schema.json"
SIMULATION_RESULT = "simulation_result_schema.json"
OPTIMIZATION_RESULT = "optimization_result_schema.json"


@lru_cache
def _load(name: str) -> dict[str, Any]:
    path = get_settings().schemas_dir / name
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


@lru_cache
def _registry() -> Registry:
    """Resolve cross-schema `$ref`s (e.g. optimization -> design) by filename and $id."""
    registry = Registry()
    for path in sorted(get_settings().schemas_dir.glob("*.json")):
        with path.open("r", encoding="utf-8") as fh:
            contents = json.load(fh)
        resource = Resource.from_contents(contents, default_specification=DRAFT202012)
        registry = registry.with_resource(path.name, resource)
        if "$id" in contents:
            registry = registry.with_resource(contents["$id"], resource)
    return registry


@lru_cache
def _validator(name: str) -> Draft202012Validator:
    return Draft202012Validator(_load(name), registry=_registry())


def get_schema(name: str) -> dict[str, Any]:
    return _load(name)


def validate_payload(name: str, payload: dict[str, Any]) -> None:
    """Raise a human-readable ValidationError when the contract is broken."""
    _validator(name).validate(payload)


def is_valid(name: str, payload: dict[str, Any]) -> bool:
    return _validator(name).is_valid(payload)


def validation_errors(name: str, payload: dict[str, Any]) -> list[str]:
    return [
        f"{'/'.join(str(p) for p in err.absolute_path) or '<root>'}: {err.message}"
        for err in sorted(_validator(name).iter_errors(payload), key=lambda e: list(e.absolute_path))
    ]


__all__ = [
    "DESIGN",
    "SIMULATION_RESULT",
    "OPTIMIZATION_RESULT",
    "get_schema",
    "validate_payload",
    "is_valid",
    "validation_errors",
    "ValidationError",
    "Path",
]
