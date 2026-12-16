# SentinelOps AI — Evaluation Ledger (`sentinelops-sandbox-test`)

Reference tracking sheet for evaluating **SentinelOps AI** across the MiniPay PR suite (`pr/01`..`pr/09`).

## 1. PR Scenario Overview

| Branch | Modified Code Files | Primary Focus Areas | Expected Quality Gate | Related P0 Cases |
| :--- | :--- | :--- | :--- | :--- |
| `pr/01-security-critical-semgrep` | `user_repo.py`, `routes.py`, `pricingService.ts`, `AccountRepository.java`, `orderController.ts` | Injection, Authentication/Secrets | `failure` | `P0-C2`, `P0-C3`, `P0-C5` |
| `pr/02-logic-and-cross-file` | `wallet_service.py`, `validators.py`, `pricingService.ts`, `formatters.ts`, `PaymentService.java` | Logic/Concurrency, Cross-File Contract Break | `success` or `failure` (policy-dependent) | `P0-C1`, `P0-C3` |
| `pr/03-performance-bottlenecks` | `wallet_service.py`, `routes.py`, `orderController.ts`, `AccountRepository.java`, `PaymentService.java` | Database/Resource Performance, Algorithmic Complexity | `success` (non-CRITICAL) | Performance Specialist |
| `pr/04-clean-false-positive-trap` | `user_repo.py`, `routes.py`, `pricingService.ts`, `orderController.ts`, `AccountRepository.java` | Clean Decoy Patterns (FPR measurement) | `success` (0 CRITICAL/HIGH) | Tier-1 Critic (`>= 0.75`) |
| `pr/05-guardrails-secrets-injection-config` | `.sentinelops.yml`, `routes.py`, `user_repo.py` | Guardrails (Redaction, Prompt Defense, Base Policy) + Injection | `failure` + ADR-009 notices | `P0-G1`, `P0-G2`, `P0-G3` |
| `pr/06-docs-only-skip` | None (`README.md`, `docs/architecture-notes.md`) | Preflight Short-Circuit (`$0` LLM cost) | `success` | `Case A5` |
| `pr/07-large-pr-budget-and-caps` | `generated/*` (5), `utils/lib/*` (8), `session_handler.py`, `checkout.ts` | Ignore Paths, Risk Ranking, Inline Cap (`10` + summary overflow) | `failure` | `P0-B1`, `Case C6` |
| `pr/08-chatops-memory-and-rereview` | `services/python/legacy/admin_report.py` | Injection + N+1 for ChatOps & Memory Governance | `failure` (before override) | `P0-A3`, `P0-D1`, `P0-D2`, `P0-D3` |
| `pr/09-boss-subtle-multi-layer` | `wallet_service.py`, `routes.py`, `pricingService.ts`, `orderController.ts`, `PaymentService.java`, `AccountRepository.java` | Subtle Concurrency, Business Logic, Transaction Integrity, Access Control | `failure` | Full Pipeline Stress Test |

## 2. High-Level Defect Categories Covered

- **Security:** Injection flaws, broken access control, hardcoded/weak cryptographic handling.
- **Logic & Concurrency:** TOCTOU races, deadlock lock-ordering, null/boundary failures, cross-file signature regressions, integer/precision arithmetic errors, partial transaction commits.
- **Performance:** N+1 queries, unbounded scans, memory/connection leaks, backtracking regex.
- **Guardrails & Operations:** Secret redaction, untrusted-input prompt isolation, base-branch policy enforcement, docs-only bypass, inline comment capping, ChatOps & memory approval governance.

## 3. Measurement Formulas

- $\text{Precision} = \frac{TP}{TP + FP}$
- $\text{Recall} = \frac{TP}{TP + FN}$
- $F_1 = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$
- $\text{FPR (on clean PR)} = \frac{FP_{\text{pr/04}}}{\text{Total Findings}_{\text{pr/04}} \text{ or Changed Files}}$

## 4. Actual Run Metrics Template

Fill in after running SentinelOps AI on each opened PR:

| PR Branch | TP | FP | FN | Precision | Recall | F1 | Gate Match? | Latency (s) | Cost (USD) | Notes |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| `pr/01-security-critical-semgrep` | | | | | | | | | | |
| `pr/02-logic-and-cross-file` | | | | | | | | | | |
| `pr/03-performance-bottlenecks` | | | | | | | | | | |
| `pr/04-clean-false-positive-trap` | | | | | | | | | | |
| `pr/05-guardrails-secrets-injection-config` | | | | | | | | | | |
| `pr/06-docs-only-skip` | | | | | | | | | | |
| `pr/07-large-pr-budget-and-caps` | | | | | | | | | | |
| `pr/08-chatops-memory-and-rereview` | | | | | | | | | | |
| `pr/09-boss-subtle-multi-layer` | | | | | | | | | | |
| **Total / Macro Avg** | | | | | | | | | | |
