# 05 --- Rule Engine Specification

## 1. Goal

Convert user-provided rule files into a canonical, versioned rule set
and evaluate code against applicable rules.

## 2. Supported source formats

-   YAML/JSON for structured rules.
-   TXT/Markdown for natural-language rules.

Structured formats are preferred for deterministic evaluation.
Natural-language rules require interpretation and may be ambiguous.

## 3. Canonical rule schema

``` json
{
  "schema_version": "1.0",
  "rule_set": {
    "name": "Example Engineering Standards",
    "version": "1",
    "description": "Project review criteria"
  },
  "rules": [
    {
      "rule_key": "SEC-001",
      "title": "Do not hardcode credentials",
      "description": "Credentials and secrets must not be embedded in source code.",
      "category": "security",
      "severity": "critical",
      "detection_method": ["static", "security"],
      "scope": {
        "languages": ["python"],
        "file_patterns": ["**/*.py"]
      },
      "enabled": true,
      "guidance": "Use environment-based secret injection or a secret manager."
    }
  ]
}
```

## 4. Required fields and enums

Required: `rule_key`, `title`, `description`, `category`, `severity`,
`enabled`. Optional: `detection_method`, `scope`, `guidance`,
`references`, `parameters`.

Categories: `security`, `correctness`, `performance`, `style`,
`maintainability`, `reliability`, `architecture`, `custom`.

Severity: `critical`, `high`, `medium`, `low`, `info`.

Detection methods: `static`, `security`, `custom`, `ai`, `manual`.

## 5. Natural-language normalization

1.  Preserve the original rule file.
2.  Split content into candidate rules using headings, numbering and
    bullet structure.
3.  Ask an LLM to propose normalized rule objects using a strict schema.
4.  Validate generated objects with Pydantic.
5.  Detect duplicates and contradictory rules.
6.  Mark ambiguous rules and expose interpretation to the user.
7.  Require confirmation for high-impact or unclear interpretations when
    appropriate.
8.  Store source text and normalized form together.

The LLM is an interpreter, not an authority. It must not add policies
absent from the user's rule file without labeling them as system
defaults or recommendations.

## 6. Rule evaluation

-   Filter by language, file pattern and enabled state.
-   Select engine based on detection method.
-   Provide only relevant rules and bounded code context to each engine.
-   Record evaluated, not-applicable, unsupported and failed states.
-   Do not claim a rule passed if it was not actually evaluated.

## 7. Rule versioning

Each normalized rule set has an immutable version or snapshot. A review
stores the exact snapshot used. Updating a rule creates a new version;
it must not rewrite historical review meaning.

## 8. Conflicts and precedence

-   Preserve all conflicting source rules.
-   Detect obvious contradictions during normalization.
-   Do not silently choose one rule.
-   Return conflict metadata and request clarification when conflict
    materially affects findings.
-   System safety constraints cannot be overridden by user rules.

## 9. Rule registry

The registry should support: - Create/import rule set. - Validate rule
set. - Retrieve version. - Enable/disable a rule. - List rules by
category/severity/language. - Create a new immutable version. - Export
canonical JSON.

## 10. Tests

Include valid and invalid JSON/YAML, malformed natural-language input,
duplicate IDs, duplicate meaning, conflicting rules, unsupported
categories, missing fields, dangerous YAML tags, ambiguous severity,
disabled rules and language-scope mismatches.
