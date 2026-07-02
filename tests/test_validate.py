from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from pawprint.validate import OPEN_PROTECTION_DEFAULTS, apply_skill_defaults, validate_file


class PawprintValidateTests(unittest.TestCase):
    def test_example_worker_is_valid(self):
        result = validate_file(REPO_ROOT / "examples" / "basic_worker.yaml")
        self.assertTrue(result.valid)
        self.assertEqual(result.errors, [])

    def test_open_skill_example_is_valid(self):
        result = validate_file(REPO_ROOT / "examples" / "open_skill.yaml")
        self.assertTrue(result.valid)
        self.assertEqual(result.errors, [])

    def test_protected_prompt_skill_example_is_valid(self):
        result = validate_file(REPO_ROOT / "examples" / "protected_prompt_skill.yaml")
        self.assertTrue(result.valid)
        self.assertEqual(result.errors, [])

    def test_vault_skill_example_is_valid(self):
        result = validate_file(REPO_ROOT / "examples" / "vault_skill.yaml")
        self.assertTrue(result.valid)
        self.assertEqual(result.errors, [])

    def test_missing_protection_defaults_to_open_behavior(self):
        document = {
            "metadata": {
                "id": "defaulted-skill",
                "name": "Defaulted Skill",
                "description": "Example",
            },
            "capabilities": [
                {"name": "safe_reply", "description": "Send a safe reply."},
            ],
            "boundaries": {
                "allow": ["safe_reply"],
                "review": [],
                "block": [],
            },
        }

        resolved = apply_skill_defaults(document)

        self.assertEqual(resolved["metadata"]["id"], "defaulted-skill")
        self.assertEqual(resolved.get("skill"), None)

        resolved_with_skill = apply_skill_defaults({**document, "skill": {}})
        self.assertEqual(resolved_with_skill["skill"]["protection"], OPEN_PROTECTION_DEFAULTS)

    def test_old_manifest_without_skill_block_remains_valid(self):
        legacy_doc = """
metadata:
  id: legacy-worker
  name: Legacy Worker
  description: Example

capabilities:
  - name: safe_reply
    description: Send a safe reply.

boundaries:
  allow:
    - safe_reply
  review: []
  block: []
""".strip()
        temp_path = Path(tempfile.gettempdir()) / "legacy-pawprint.yaml"
        temp_path.write_text(legacy_doc, encoding="utf-8")
        try:
            result = validate_file(temp_path)
        finally:
            temp_path.unlink(missing_ok=True)
        self.assertTrue(result.valid)
        self.assertEqual(result.errors, [])

    def test_unknown_protection_level_fails_validation(self):
        invalid_doc = """
metadata:
  id: invalid-protection-worker
  name: Invalid Protection Worker
  description: Example

capabilities:
  - name: safe_reply
    description: Send a safe reply.

boundaries:
  allow:
    - safe_reply
  review: []
  block: []

skill:
  protection:
    level: secret
    raw_prompt_visible_to_model: false
    examples_visible_to_model: false
    allow_prompt_export: false
    allow_training_use: false
    allow_distillation: false
    require_no_train_route: true
    watermark_outputs: true
    monitor_extraction: true
""".strip()
        temp_path = Path(tempfile.gettempdir()) / "invalid-protection-level-pawprint.yaml"
        temp_path.write_text(invalid_doc, encoding="utf-8")
        try:
            result = validate_file(temp_path)
        finally:
            temp_path.unlink(missing_ok=True)
        self.assertFalse(result.valid)
        self.assertIn("$.skill.protection.level must be one of ['open', 'protected', 'vault']", result.errors)

    def test_extra_protection_fields_fail_validation(self):
        invalid_doc = """
metadata:
  id: invalid-extra-field-worker
  name: Invalid Extra Field Worker
  description: Example

capabilities:
  - name: safe_reply
    description: Send a safe reply.

boundaries:
  allow:
    - safe_reply
  review: []
  block: []

skill:
  protection:
    level: protected
    raw_prompt_visible_to_model: false
    examples_visible_to_model: false
    allow_prompt_export: false
    allow_training_use: false
    allow_distillation: false
    require_no_train_route: true
    watermark_outputs: true
    monitor_extraction: true
    extra_policy_field: true
""".strip()
        temp_path = Path(tempfile.gettempdir()) / "invalid-extra-protection-field-pawprint.yaml"
        temp_path.write_text(invalid_doc, encoding="utf-8")
        try:
            result = validate_file(temp_path)
        finally:
            temp_path.unlink(missing_ok=True)
        self.assertFalse(result.valid)
        self.assertIn("$.skill.protection.extra_policy_field is not allowed by the Pawprint schema", result.errors)

    def test_top_level_boundary_protection_is_valid(self):
        protected_doc = """
metadata:
  id: boundary-protection-worker
  name: Boundary Protection Worker
  description: Example

capabilities:
  - name: safe_reply
    description: Send a safe reply.

boundaries:
  allow:
    - safe_reply
  review: []
  block: []

protection:
  level: protected
  assets:
    - customer_data
    - external_write
  handling: cautious
""".strip()
        temp_path = Path(tempfile.gettempdir()) / "valid-boundary-protection-pawprint.yaml"
        temp_path.write_text(protected_doc, encoding="utf-8")
        try:
            result = validate_file(temp_path)
        finally:
            temp_path.unlink(missing_ok=True)
        self.assertTrue(result.valid)
        self.assertEqual(result.errors, [])

    def test_invalid_top_level_boundary_protection_field_fails_validation(self):
        invalid_doc = """
metadata:
  id: invalid-boundary-protection-worker
  name: Invalid Boundary Protection Worker
  description: Example

capabilities:
  - name: safe_reply
    description: Send a safe reply.

boundaries:
  allow:
    - safe_reply
  review: []
  block: []

protection:
  level: protected
  assets:
    - customer_data
  handling: cautious
  gatewayPolicy: strict
""".strip()
        temp_path = Path(tempfile.gettempdir()) / "invalid-boundary-protection-pawprint.yaml"
        temp_path.write_text(invalid_doc, encoding="utf-8")
        try:
            result = validate_file(temp_path)
        finally:
            temp_path.unlink(missing_ok=True)
        self.assertFalse(result.valid)
        self.assertIn("$.protection.gatewayPolicy is not allowed by the Pawprint schema", result.errors)


if __name__ == "__main__":
    unittest.main()
