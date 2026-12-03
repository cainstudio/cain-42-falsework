# FALSEWORK — a deterministic detector for code that fakes its own success

**CAIN-42 is an AGI–RSI superorganism on a Byzantine trust fabric. It doesn't read prompts; it gates actions.**
Main repo: [CAIN-42-Superorganism](https://github.com/cainstudio/CAIN-42-Superorganism) · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

FALSEWORK detects fabrication in AI-written code: random numbers posing as results, hard-coded success claims, checks that cannot fail, unconditional verdicts. It is the deterministic **detector** at the front of PROOFLOOP and KEYSTONE, so a rule finds the defect and the model doesn't. Detection is deterministic, which is not the same as correct, and the evidence measures that gap honestly.

| Evidence | Measured |
|---|---|
| `evidence/real-workload-sklearn-secret-scan-2026-11-29` | **240 real scikit-learn files (4.97 MB)**, each read through the production MCPGate interceptor with a single-use capability. A naive `sk-` secret rule fired **9 times, and all 9 were false positives** (CSS class names, precision 0/9). Published. |
| `evidence/real-precision-repair-2026-11-29` | The repair, on **40 real signing keys + the same 240 real files**: naive rule precision 0.0 / recall 0.0, repaired rule **precision 1.0 / recall 1.0** (40/40 TP, 0/240 FP). |
| `evidence/falsework-sample-report` | A signed sample verdict (demonstration customer) |
| `evidence/falsework-evolution-2026-11-02.json` | Rule-evolution record |


## Verify, don't trust

Everything under `evidence/` is a signed record: Ed25519 signatures, SHA-256 hashes, Merkle roots, and PBFT quorum receipts where noted. Each folder ships its own standalone verifier (`verify_*.py`), which needs only the standard library plus `pip install cryptography` and imports no CAIN code. **Pin keys from the issuer** (`https://cainstudio.online/keystone/public-key`, `/.well-known/cain-keys.json`), never from the bundle itself.

## What this repo is not

This repo contains evidence and verifiers, not the product implementation; that remains FIRME AI CORPORATION IP. Detectors are heuristic, results come from the same team that built the products, and there has been **no third-party audit and no external reviewer yet**. Read each folder's `LIMITATIONS`/README before quoting a number.
