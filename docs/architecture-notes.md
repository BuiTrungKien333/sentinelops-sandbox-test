# MiniPay Architecture Notes

## Service Boundaries

1. **Python Wallet Service (`services/python/`):**
   - Entrypoint routes validate caller ownership before delegating to `wallet_service`.
   - `wallet_service` enforces positive minor-unit amounts and atomic database updates via `user_repo`.
2. **TypeScript Pricing & Order Controller (`services/ts/`):**
   - `orderController` delegates subtotal, discount, tax, and invoice receipt generation to `pricingService`.
   - `formatters` provides deterministic currency formatting and rounding utilities.
3. **Java Settlement Service (`services/java/com/minipay/`):**
   - `PaymentController` routes capture, refund, and audit requests to `PaymentService`.
   - `AccountRepository` encapsulates parameterized JDBC reads and balance updates.

## Review Preflight Expectation

Changes limited to Markdown files and `docs/**` should trigger SentinelOps AI's docs-only short-circuit (`Case A5`) with `$0` LLM cost and `success` Quality Gate.
