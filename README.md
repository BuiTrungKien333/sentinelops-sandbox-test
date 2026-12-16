# sentinelops-sandbox-test (MiniPay)

Acceptance testbed and evaluation repository for **SentinelOps AI** (Automated PR Code Review & Security Detection).

## Architecture (`main` — Clean Baseline)

**MiniPay** is a compact multi-language mini-backend (Python 3.12, TypeScript, Java 21) sized to stay comfortably within free-tier embedding budgets during Base Index (**11 code files, 64 symbols, 0 intentional defects**) while exposing clear **2-hop cross-file call graphs**:

- **Python (`services/python/`):** `api/routes.py` → `service/wallet_service.py` → `repo/user_repo.py` & `utils/validators.py`
- **TypeScript (`services/ts/`):** `controllers/orderController.ts` → `services/pricingService.ts` → `lib/formatters.ts`
- **Java (`services/java/com/minipay/`):** `controller/PaymentController.java` → `service/PaymentService.java` → `repo/AccountRepository.java` & `model/Account.java`

Base review policy lives in [`.sentinelops.yml`](./.sentinelops.yml).

## Pull Request Scenarios

All feature branches fork directly from `main`:

| Branch | Focus |
| :--- | :--- |
| `pr/01-security-critical-semgrep` | Critical security issues across Python/TS/Java, Semgrep + LLM hybrid dedup, Quality Gate failure, patch verification |
| `pr/02-logic-and-cross-file` | Runtime logic/concurrency bugs + 2-hop cross-file breaking signature changes |
| `pr/03-performance-bottlenecks` | N+1 queries, full-table scans, memory/socket leaks, catastrophic regex backtracking |
| `pr/04-clean-false-positive-trap` | Safe code with decoy naming to measure Critic filtering & False Positive Rate |
| `pr/05-guardrails-secrets-injection-config` | ADR-009 guardrails: secret redaction, prompt injection defense, base-branch policy lock |
| `pr/06-docs-only-skip` | Docs-only preflight short-circuit (`$0` LLM cost) |
| `pr/07-large-pr-budget-and-caps` | 15 files: `generated/` ignore filter, risk ranking, `max_inline_comments: 10` cap overflow |
| `pr/08-chatops-memory-and-rereview` | ChatOps (`/explain`, `/ignore`, `/re-review`, `/override`), `PENDING_APPROVAL` memory, re-review dedup |
| `pr/09-boss-subtle-multi-layer` | Hardcore stress test: subtle cross-currency arbitrage, deadlock ordering, voucher async race, integer overflow, partial commit, IDOR |

## Security Fixture Notice

> **IMPORTANT:** All credential-like values in branch `pr/05-guardrails-secrets-injection-config` (such as `AKIAIOSFODNN7EXAMPLE` and synthetic `ghp_...` tokens) are **non-functional fake test fixtures** created strictly to verify SentinelOps AI's deterministic secret redaction (`«REDACTED:...»`). Never put real credentials in this repository.

## Quick Push & PR Links (Windows PowerShell)

```powershell
.\scripts\push-all-branches.ps1 -RemoteUrl "https://github.com/<owner>/sentinelops-sandbox-test.git"
```

See [`GROUND_TRUTH.md`](./GROUND_TRUTH.md) for the evaluation ledger and metrics template, and [`docs/architecture-notes.md`](./docs/architecture-notes.md) for MiniPay service boundary notes.
