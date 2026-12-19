# FALSEWORK Open-Core

**Deterministic scanner for suspicious or misleading test/validation code.**

FALSEWORK Open-Core scans Python test code for patterns that appear to pass without actually verifying the claimed behavior.

> **Provenance:** FALSEWORK Open-Core is an independently implemented open-source scanner. It is **not** the publication of FIRME AI CORPORATION's proprietary CAIN-42 implementation.

## What it detects (v0.1.0, Python)

| Rule | What it flags | Kind |
|---|---|---|
| FW001 | Unconditional pass/return/empty test body | confirmed/heuristic |
| FW002 | Tautological assertions (`assert True`, constant equality) | confirmed |
| FW003 | Assertion-free test functions (no assert/raises) | heuristic |
| FW004 | Assertions only on mock objects/return values | heuristic |
| FW005 | Hardcoded variable compared to same constant it was assigned | heuristic |

## What it does NOT do
- Does not execute scanned code.
- Does not prove a test is invalid; it reports suspicious patterns with explanations.
- Does not support languages other than Python in v0.1.0.
- Not a replacement for code review, mutation testing, or semantic test analysis.
- No AI/LLM detection. Deterministic static/AST heuristics only.

## Install (from source)

```bash
git clone https://github.com/cainstudio/cain-42-falsework.git
cd cain-42-falsework
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Quick start

```bash
falsework scan ./examples/flawed --format text
falsework scan ./examples/flawed --format json
```

Example JSON output (shape):

```json
{
  "product": "falsework-open-core",
  "version": "0.1.0",
  "files_scanned": 1,
  "findings": [
    {
      "rule_id": "FW001",
      "title": "Unconditional pass test",
      "severity": "high",
      "confidence": "high",
      "file": ".../test_example.py",
      "line": 2,
      "column": 4,
      "evidence": "pass",
      "explanation": "Test contains only `pass`, so it always succeeds without verifying behavior.",
      "remediation": "Replace pass with real setup, execution, and assertions."
    }
  ],
  "summary": {"total_findings": 1, "by_severity": {"high": 1, "medium": 0, "low": 0}}
}
```

## CLI

```bash
falsework scan <path> [--format text|json] [--exclude NAME] [--max-bytes N] [--fail-on-error]
```

Exit codes:
- `0` — scan completed, no findings
- `1` — scan completed, findings reported
- `2` — usage/runtime/scan error

## CI usage

```yaml
- run: pip install falsework-open-core
- run: falsework scan tests --format json --fail-on-error
```

## Security model

- Default scan is local/offline and does **not** execute scanned code.
- No network calls, no dependency installs from scanned repos.
- Resource limits: max file size (`--max-bytes`, default 1,000,000 bytes).
- Skips common vendor dirs (`.git`, `node_modules`, `.venv`, etc.).

## Limitations

- Python-only in v0.1.0 (AST-based rules for `test_*` functions).
- Heuristic rules can produce false positives and false negatives.
- Cannot determine semantic correctness of assertions.
- Does not detect all fake-test patterns.
- No third-party security audit.

## Development

```bash
PYTHONPATH=src python3 -m pytest -q
python3 -m build
```

## License

Apache-2.0. See [LICENSE](LICENSE).

Historical CAIN evidence/verifier artifacts remain in `evidence/` and are separate from this new open-core scanner implementation.
