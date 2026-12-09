#!/usr/bin/env python3
"""Lightweight structural checks for OpenAPI 3.x JSON/YAML documents.

This is a pre-flight helper, not a replacement for an official OpenAPI validator.
JSON uses the standard library. YAML requires PyYAML:
    python3 -m pip install pyyaml
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load_document(path: Path) -> Any:
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(raw)
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "YAML input requires PyYAML. Install it with: python3 -m pip install pyyaml"
        ) from exc
    return yaml.safe_load(raw)


def validate(document: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["The document root must be an object."]

    version = document.get("openapi")
    if not isinstance(version, str) or not version.startswith("3."):
        errors.append("The 'openapi' field must identify an OpenAPI 3.x version.")

    info = document.get("info")
    if not isinstance(info, dict):
        errors.append("The 'info' field must be an object.")
    else:
        for key in ("title", "version"):
            if not isinstance(info.get(key), str) or not info[key].strip():
                errors.append(f"info.{key} must be a non-empty string.")

    paths = document.get("paths")
    if not isinstance(paths, dict) or not paths:
        errors.append("'paths' must be a non-empty object.")
    else:
        supported_methods = {
            "get", "put", "post", "delete", "options", "head", "patch", "trace"
        }
        operation_count = 0
        for path_name, path_item in paths.items():
            if not isinstance(path_name, str) or not path_name.startswith("/"):
                errors.append(f"Path key {path_name!r} must start with '/'.")
            if not isinstance(path_item, dict):
                errors.append(f"Path item {path_name!r} must be an object.")
                continue
            for method, operation in path_item.items():
                if method.lower() not in supported_methods:
                    continue
                operation_count += 1
                if not isinstance(operation, dict):
                    errors.append(f"{method.upper()} {path_name} must be an object.")
                    continue
                if not isinstance(operation.get("responses"), dict) or not operation["responses"]:
                    errors.append(f"{method.upper()} {path_name} must define responses.")
                operation_id = operation.get("operationId")
                if operation_id is not None and not isinstance(operation_id, str):
                    errors.append(f"{method.upper()} {path_name} operationId must be a string.")
        if operation_count == 0:
            errors.append("No HTTP operations were found under 'paths'.")

    servers = document.get("servers")
    if servers is not None and not isinstance(servers, list):
        errors.append("'servers', when present, must be an array.")

    components = document.get("components")
    if components is not None and not isinstance(components, dict):
        errors.append("'components', when present, must be an object.")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path, help="OpenAPI JSON or YAML file")
    args = parser.parse_args()

    if not args.document.is_file():
        print(f"ERROR: file not found: {args.document}", file=sys.stderr)
        return 2

    try:
        document = load_document(args.document)
    except (OSError, UnicodeError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"ERROR: could not load document: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # YAML parser and malformed document errors
        print(f"ERROR: could not parse document: {exc}", file=sys.stderr)
        return 2

    errors = validate(document)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print(f"\n{len(errors)} issue(s) found.")
        return 1

    print("PASS: basic OpenAPI 3.x structural checks passed.")
    print("NOTE: run a full OpenAPI validator and platform-specific tests before release.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
