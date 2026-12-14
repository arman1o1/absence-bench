# AbsenceBench

**Open-source 4M-token Global Absence Detection (Negative-Proof) & Context-Rot Scaling Benchmark.**

Standard needle-in-a-haystack benchmarks test whether a model can find a sentence that *exists*â€”which simple RAG or grep solves trivially. **AbsenceBench** tests **Global Absence Detection**: given up to **18,181 microservice route handlers** (3.09M+ tokens) where every single handler enforces `require_auth(...)` **except one**, find the single unguarded handler. Because there is no keyword or embedding for *missing* code, standard RAG scores **0%**.

---

## Live SubQ Savant 1.4 Scaling Curve (129K â†’ 3.09M Tokens Â· 5/5 PASS)

Executed live against `subq-savant-1.4` (`docs/live_savant_absence_bench.html`):

| Prompt Tokens | Microservice Size | Missing Auth Handler Found | Latency | Cost (USD) | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **129,675** | 775 routes | `handle_payouts_0480` | 6.0s | \$0.0130 | **PASS** |
| **525,113** | 3,103 routes | `handle_audit_1923` | 11.4s | \$0.0526 | **PASS** |
| **1,028,243** | 6,060 routes | `handle_ledger_3757` | 53.0s | \$0.1029 | **PASS** |
| **2,059,524** | 12,121 routes | `handle_billing_7515` | 60.9s | \$0.2060 | **PASS** |
| **3,090,633** | **18,181 routes** | **`handle_schedules_11272`** | **71.3s** | **\$0.3091** | **PASS** |

- **5 / 5 exact negative-proof accuracy** all the way to **3.09 million tokens** (3Ã— larger than 1M dense models).
- **Sub-linear wall-clock scaling** from 1M to 3M tokens (**53.0s â†’ 60.9s â†’ 71.3s**).

---

## Quickstart

```bash
pip install -e ".[dev]"
pytest

export SUBQ_API_KEY="your_key"
absence-bench \
  --scales 128000,512000,1000000,2000000,3000000 \
  --depth 0.62 \
  --reasoning low \
  --html-out docs/live_savant_absence_bench.html \
  --json-out docs/live_savant_absence_bench.json
```

Works with any OpenAI-compatible long-context endpoint (`--base-url`, `--model`).

---

## License

MIT
