"""Unit and security tests for RuleParserService (05_RULE_ENGINE.md)."""

from pathlib import Path
from uuid import uuid4

import pytest
from app.core.exceptions import RuleParseError, RuleValidationError
from app.domain.enums import Confidence, RuleCategory, Severity
from app.infrastructure.storage.local import LocalStorageBackend
from app.ingestion.rules.parser import RuleParserService, _LLMRuleBatch, _LLMRuleItem


class _FakeLLMProvider:
    @property
    def provider_name(self) -> str:
        return "fake"

    @property
    def model_name(self) -> str:
        return "fake-qwen"

    async def generate_structured(self, system_prompt: str, user_prompt: str, response_schema):
        return _LLMRuleBatch(
            rules=[
                _LLMRuleItem(
                    rule_key="NL-001",
                    title="Never hardcode API keys",
                    description="Do not hardcode API keys in source files.",
                    category=RuleCategory.SECURITY,
                    severity=Severity.HIGH,
                    ambiguous=False,
                )
            ]
        )


async def test_parse_valid_yaml_rules(tmp_path: Path) -> None:
    storage = LocalStorageBackend(tmp_path / "storage")
    parser = RuleParserService(storage=storage)
    yaml_content = """
schema_version: "1.0"
rules:
  - rule_key: SEC-001
    title: No hardcoded secrets
    description: Secrets must come from env vars.
    category: security
    severity: critical
    detection_method: [static, security]
    enabled: true
"""
    res = await parser.parse_and_snapshot(uuid4(), "rules.yaml", yaml_content)
    assert len(res.snapshot.rules) == 1
    assert res.snapshot.rules[0].rule_key == "SEC-001"
    assert res.snapshot.rules[0].severity == Severity.CRITICAL


async def test_dangerous_yaml_tag_rejected(tmp_path: Path) -> None:
    storage = LocalStorageBackend(tmp_path / "storage")
    parser = RuleParserService(storage=storage)
    malicious_yaml = "rules:\n  - !!python/object/apply:os.system ['echo pwned']\n"
    with pytest.raises(RuleParseError):
        await parser.parse_and_snapshot(uuid4(), "evil.yml", malicious_yaml)


async def test_duplicate_rule_key_rejected(tmp_path: Path) -> None:
    storage = LocalStorageBackend(tmp_path / "storage")
    parser = RuleParserService(storage=storage)
    json_content = """{
      "rules": [
        {"rule_key": "R1", "title": "One", "description": "D1",
         "category": "style", "severity": "low"},
        {"rule_key": "R1", "title": "Two", "description": "D2",
         "category": "style", "severity": "low"}
      ]
    }"""
    with pytest.raises(RuleValidationError):
        await parser.parse_and_snapshot(uuid4(), "rules.json", json_content)


async def test_nl_rules_with_llm_and_conflict_detection(tmp_path: Path) -> None:
    storage = LocalStorageBackend(tmp_path / "storage")
    parser = RuleParserService(storage=storage, llm_provider=_FakeLLMProvider())
    res = await parser.parse_and_snapshot(uuid4(), "rules.md", "- Never hardcode API keys\n")
    assert len(res.snapshot.rules) == 1
    assert res.snapshot.rules[0].confidence == Confidence.MEDIUM

    # Deterministic fallback without LLM + contradiction detection
    det_parser = RuleParserService(storage=storage, llm_provider=None)
    conflict_text = (
        "- Always use type annotations on public functions.\n"
        "- Never use type annotations on public functions.\n"
    )
    conflict_res = await det_parser.parse_and_snapshot(uuid4(), "conflict.txt", conflict_text)
    assert any("contradiction" in w.lower() for w in conflict_res.warnings)
