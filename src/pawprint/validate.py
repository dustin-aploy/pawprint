from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
import re
import sys
from typing import Any


@dataclass(slots=True)
class ValidationResult:
    valid: bool
    errors: list[str]


class SchemaValidationError(ValueError):
    """Raised when a Pawprint document cannot be parsed or validated."""


OPEN_PROTECTION_DEFAULTS = {
    "level": "open",
    "raw_prompt_visible_to_model": True,
    "examples_visible_to_model": True,
    "allow_prompt_export": True,
    "allow_training_use": False,
    "allow_distillation": False,
    "require_no_train_route": False,
    "watermark_outputs": False,
    "monitor_extraction": False,
}


PROTECTED_PROTECTION_DEFAULTS = {
    "level": "protected",
    "raw_prompt_visible_to_model": False,
    "examples_visible_to_model": False,
    "allow_prompt_export": False,
    "allow_training_use": False,
    "allow_distillation": False,
    "require_no_train_route": True,
    "watermark_outputs": True,
    "monitor_extraction": True,
}


VAULT_PROTECTION_DEFAULTS = {
    "level": "vault",
    "raw_prompt_visible_to_model": False,
    "examples_visible_to_model": False,
    "allow_prompt_export": False,
    "allow_training_use": False,
    "allow_distillation": False,
    "require_no_train_route": True,
    "watermark_outputs": True,
    "monitor_extraction": True,
    "max_calls_per_user_per_day": 100,
}


def validate_file(path: str | Path) -> ValidationResult:
    document = _load_document(Path(path))
    schema = _load_schema()
    errors = _validate_with_schema(document, schema, "$", schema)
    errors.extend(_validate_pawprint_rules(document))
    return ValidationResult(valid=not errors, errors=errors)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: pawprint-validate <pawprint.yaml|pawprint.json>", file=sys.stderr)
        return 2

    path = Path(args[0])
    try:
        result = validate_file(path)
    except (OSError, json.JSONDecodeError, SchemaValidationError) as exc:
        print(f"invalid: {path}", file=sys.stderr)
        print(str(exc), file=sys.stderr)
        return 1

    if not result.valid:
        print(f"invalid: {path}", file=sys.stderr)
        for error in result.errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"valid: {path}")
    return 0


def _load_schema() -> dict[str, Any]:
    return json.loads(resources.files("pawprint").joinpath("schemas", "pawprint.schema.json").read_text(encoding="utf-8"))


def _load_document(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
    else:
        data = _load_yaml_file(path)
    if not isinstance(data, dict):
        raise SchemaValidationError("Pawprint document must be a JSON or YAML object")
    return data


def _validate_with_schema(instance: Any, schema: dict[str, Any], path: str, root_schema: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if "$ref" in schema:
        resolved = _resolve_ref(schema["$ref"], root_schema)
        return _validate_with_schema(instance, resolved, path, root_schema)
    if "oneOf" in schema:
        variants = []
        for option in schema["oneOf"]:
            option_errors = _validate_with_schema(instance, option, path, root_schema)
            if not option_errors:
                variants.append(option)
        if len(variants) != 1:
            errors.append(f"{path} must match exactly one schema option")
        return errors
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path} must equal {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path} must be one of {schema['enum']!r}")
    if instance is None:
        return errors

    schema_type = schema.get("type")
    if schema_type == "object":
        if not isinstance(instance, dict):
            return errors + [f"{path} must be an object"]
        required = schema.get("required", [])
        for key in required:
            if key not in instance:
                errors.append(f"{path}.{key} is required")
        properties = schema.get("properties", {})
        pattern_properties = schema.get("patternProperties", {})
        additional_allowed = schema.get("additionalProperties", True)
        for key, value in instance.items():
            if key in properties:
                errors.extend(_validate_with_schema(value, properties[key], f"{path}.{key}", root_schema))
                continue
            matched_pattern = False
            for pattern, pattern_schema in pattern_properties.items():
                if re.fullmatch(pattern, key):
                    errors.extend(_validate_with_schema(value, pattern_schema, f"{path}.{key}", root_schema))
                    matched_pattern = True
                    break
            if matched_pattern:
                continue
            if additional_allowed is False:
                errors.append(f"{path}.{key} is not allowed by the Pawprint schema")
            elif isinstance(additional_allowed, dict):
                errors.extend(_validate_with_schema(value, additional_allowed, f"{path}.{key}", root_schema))
        return errors

    if schema_type == "array":
        if not isinstance(instance, list):
            return errors + [f"{path} must be an array"]
        if len(instance) < schema.get("minItems", 0):
            errors.append(f"{path} must contain at least {schema['minItems']} items")
        item_schema = schema.get("items")
        if item_schema is not None:
            for index, item in enumerate(instance):
                errors.extend(_validate_with_schema(item, item_schema, f"{path}[{index}]", root_schema))
        return errors

    if schema_type == "string":
        if not isinstance(instance, str):
            return errors + [f"{path} must be a string"]
        if len(instance) < schema.get("minLength", 0):
            errors.append(f"{path} must be at least {schema['minLength']} characters")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], instance):
            errors.append(f"{path} does not match required pattern")
        return errors

    if schema_type == "integer":
        if not isinstance(instance, int) or isinstance(instance, bool):
            return errors + [f"{path} must be an integer"]
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path} must be >= {schema['minimum']}")
        if "exclusiveMinimum" in schema and instance <= schema["exclusiveMinimum"]:
            errors.append(f"{path} must be > {schema['exclusiveMinimum']}")
        return errors

    if schema_type == "number":
        if not isinstance(instance, (int, float)) or isinstance(instance, bool):
            return errors + [f"{path} must be a number"]
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path} must be >= {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path} must be <= {schema['maximum']}")
        if "exclusiveMinimum" in schema and instance <= schema["exclusiveMinimum"]:
            errors.append(f"{path} must be > {schema['exclusiveMinimum']}")
        return errors

    if schema_type == "boolean":
        if not isinstance(instance, bool):
            errors.append(f"{path} must be a boolean")
        return errors

    return errors


def _resolve_ref(ref: str, root_schema: dict[str, Any]) -> dict[str, Any]:
    if ref.startswith("#/"):
        target = root_schema
        for part in ref[2:].split("/"):
            target = target[part]
        return target
    raise SchemaValidationError(f"Unsupported schema reference: {ref}")


def _validate_pawprint_rules(config: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    capabilities = config.get("capabilities")
    boundaries = config.get("boundaries")
    if not isinstance(capabilities, list) or not isinstance(boundaries, dict):
        return errors

    capability_set = {
        str(item.get("name", "")).strip()
        for item in capabilities
        if isinstance(item, dict) and str(item.get("name", "")).strip()
    }
    if not capability_set:
        return errors

    return errors


def apply_skill_defaults(document: dict[str, Any]) -> dict[str, Any]:
    skill = document.get("skill")
    if not isinstance(skill, dict):
        return dict(document)

    resolved = dict(document)
    resolved_skill = dict(skill)
    protection = skill.get("protection")
    resolved_skill["protection"] = _resolved_protection_defaults(protection)
    resolved["skill"] = resolved_skill
    return resolved


def _resolved_protection_defaults(protection: Any) -> dict[str, Any]:
    if not isinstance(protection, dict):
        return dict(OPEN_PROTECTION_DEFAULTS)

    level = protection.get("level")
    if level == "protected":
        defaults = PROTECTED_PROTECTION_DEFAULTS
    elif level == "vault":
        defaults = VAULT_PROTECTION_DEFAULTS
    else:
        defaults = OPEN_PROTECTION_DEFAULTS
    resolved = dict(defaults)
    for key, value in protection.items():
        resolved[key] = value
    return resolved


def _load_yaml_file(path: Path) -> dict[str, Any]:
    return _yaml_loads(path.read_text(encoding="utf-8"))


def _yaml_loads(text: str) -> Any:
    lines = []
    for number, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        lines.append((number, indent, raw.strip()))
    if not lines:
        return {}
    value, index = _parse_block(lines, 0, lines[0][1])
    if index != len(lines):
        raise SchemaValidationError(f"Unexpected trailing content near line {lines[index][0]}")
    return value


def _parse_block(lines: list[tuple[int, int, str]], index: int, indent: int) -> tuple[Any, int]:
    if index >= len(lines):
        return {}, index
    if lines[index][1] != indent:
        raise SchemaValidationError(f"Unexpected indentation near line {lines[index][0]}")
    if lines[index][2].startswith("- "):
        return _parse_sequence(lines, index, indent)
    return _parse_mapping(lines, index, indent)


def _parse_mapping(lines: list[tuple[int, int, str]], index: int, indent: int) -> tuple[dict[str, Any], int]:
    mapping: dict[str, Any] = {}
    while index < len(lines):
        line_no, line_indent, text = lines[index]
        if line_indent < indent:
            break
        if line_indent > indent:
            raise SchemaValidationError(f"Unexpected indentation near line {line_no}")
        if text.startswith("- "):
            break
        key, has_value, remainder = _split_key_value(text, line_no)
        index += 1
        if has_value:
            mapping[key] = _parse_scalar(remainder)
            continue
        if index >= len(lines) or lines[index][1] <= indent:
            mapping[key] = {}
            continue
        child, index = _parse_block(lines, index, lines[index][1])
        mapping[key] = child
    return mapping, index


def _parse_sequence(lines: list[tuple[int, int, str]], index: int, indent: int) -> tuple[list[Any], int]:
    items: list[Any] = []
    while index < len(lines):
        line_no, line_indent, text = lines[index]
        if line_indent < indent:
            break
        if line_indent != indent or not text.startswith("- "):
            break
        content = text[2:].strip()
        index += 1
        if not content:
            if index >= len(lines) or lines[index][1] <= indent:
                items.append(None)
                continue
            child, index = _parse_block(lines, index, lines[index][1])
            items.append(child)
            continue
        if _looks_like_mapping(content):
            key, has_value, remainder = _split_key_value(content, line_no)
            item: dict[str, Any] = {}
            if has_value:
                item[key] = _parse_scalar(remainder)
            else:
                item[key] = {}
            if index < len(lines) and lines[index][1] > indent:
                child, index = _parse_block(lines, index, lines[index][1])
                if not isinstance(child, dict):
                    raise SchemaValidationError(f"List item near line {line_no} must contain a mapping")
                item.update(child)
            items.append(item)
            continue
        items.append(_parse_scalar(content))
    return items, index


def _split_key_value(text: str, line_no: int) -> tuple[str, bool, str]:
    if ":" not in text:
        raise SchemaValidationError(f"Expected ':' in mapping near line {line_no}")
    key, remainder = text.split(":", 1)
    key = key.strip()
    if not key:
        raise SchemaValidationError(f"Empty key near line {line_no}")
    remainder = remainder.strip()
    return key, bool(remainder), remainder


def _looks_like_mapping(text: str) -> bool:
    if text.startswith("[") or text.startswith("{"):
        return False
    return ":" in text


def _parse_scalar(value: str) -> Any:
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part.strip()) for part in _split_flow_items(inner)]
    if value.startswith(('"', "'")) and value.endswith(('"', "'")):
        return value[1:-1]
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered in {"null", "none"}:
        return None
    if re.fullmatch(r"-?[0-9]+", value):
        return int(value)
    if re.fullmatch(r"-?[0-9]+\.[0-9]+", value):
        return float(value)
    return value


def _split_flow_items(text: str) -> list[str]:
    items: list[str] = []
    current: list[str] = []
    quote = None
    depth = 0
    for char in text:
        if quote:
            current.append(char)
            if char == quote:
                quote = None
            continue
        if char in {'"', "'"}:
            quote = char
            current.append(char)
            continue
        if char in "[{":
            depth += 1
        elif char in "]}":
            depth -= 1
        if char == "," and depth == 0:
            items.append("".join(current).strip())
            current = []
            continue
        current.append(char)
    if current:
        items.append("".join(current).strip())
    return items


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
