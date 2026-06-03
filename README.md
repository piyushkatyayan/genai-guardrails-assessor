# genai-guardrails-assessor

**A pre-deployment decision gate for GenAI / LLM use cases.**

Each guardrail is mapped to **OWASP LLM Top 10**, **NIST AI RMF** and **ISO 42001**. Feed in a use case's answers and the tool returns a clear decision — `APPROVE`, `APPROVE-WITH-ACTIONS`, or `BLOCK` — naming exactly which mandatory gate failed.

The principle from my work: emerging tech should be adopted *safely*, not blocked by default. A use case that satisfies every mandatory control is approved; one that fails a mandatory control is blocked until it is fixed; a partial answer on a mandatory control is approved with required actions.

> Illustrative reference project. Contains **no client data**.

## Quick start

```bash
pip install -r requirements.txt
python assessor.py
```

On Windows, if `python` is not recognised, use `py`.

## Example output

```
============================================================
 genai-guardrails-assessor
 Use case : Internal policy-drafting assistant
 DECISION : APPROVE-WITH-ACTIONS
============================================================

 ACTION REQUIRED — mandatory gate only partial:
  [G-02] (partial) Is prompt-injection / untrusted-input handling tested?
        frameworks: OWASP LLM01 (Prompt Injection), NIST AI RMF MEASURE
 ...
```

The script exits with a non-zero code on `BLOCK`, so it can be dropped into a CI/CD pipeline as a hard gate before an AI feature ships.

## How it works

- **`guardrails.yaml`** — each gate has a question, a `mandatory` flag, and the frameworks it maps to.
- **`sample_usecase.yaml`** — the answers (`yes` / `no` / `partial`) for one use case.
- **`assessor.py`** — any failed mandatory gate → BLOCK; a partial mandatory gate → APPROVE-WITH-ACTIONS; otherwise APPROVE.

## Files

| File | Purpose |
|---|---|
| `assessor.py` | the decision gate |
| `guardrails.yaml` | guardrails mapped to frameworks |
| `sample_usecase.yaml` | a use case to assess |
| `requirements.txt` | dependencies |

## License

MIT — see [LICENSE](LICENSE).
