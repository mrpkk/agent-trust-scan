# What a spend audit finds: 7 patterns that cost agents money

An agent with a wallet pays per call. Each call is small — often under a cent — so nobody
reviews the bill. A month later the total is real money, and the log has a story: retries that
paid twice, calls that failed but were billed, prices that drifted above the quote, refunds that
never arrived.

These are the seven patterns that show up when you export a month of agent payments and reconcile
them. None requires an attacker; ordinary errors are enough.

## 1. The retry that paid twice

A request times out after the payment settled. The client retries. Without an idempotency key
bound to the purchase intent, the second retry is a second charge for the same resource.

**In the logs:** two settled charges with the same request id, resource and amount, seconds apart.
**The control:** an idempotency key per intent, stored before signing; a retry returns the original
result instead of paying again.

## 2. The call that failed but was billed

The provider charges on request, then the resource errors. The agent moves on. No refund row
appears anywhere.

**In the logs:** `status=failed` with a settlement and no matching credit.
**The control:** failed and partial calls map to a refund or credit, and reconciliation counts them.

## 3. The price that drifted

The quote said $0.01; the settlement says $0.03 because the call used a higher tier or more usage.
The agent does not compare the two.

**In the logs:** quote and settled amounts differ per call; the difference is never explained.
**The control:** bind the quote to the settlement, and alert when the settled amount exceeds the
quote by more than a set threshold.

## 4. The refund that never arrived

The provider promises refunds for failed calls. The dashboard says “refunded”. The wallet says
otherwise.

**In the logs:** refunds expected for a set of calls, none present.
**The control:** a refund SLA, a refund column in the ledger, and a monthly match against the
provider's invoice or on-chain transfers.

## 5. The loop

A tool returns 500, the agent retries, the tool returns 500 again. Every retry is a paid call.
A daily cap does not help at 3 a.m.; the balance drains in minutes.

**In the logs:** the same payee, the same amount, dozens of charges in a short window.
**The control:** a per-minute cap and a circuit breaker, not only a daily cap; stop after N
identical failures.

## 6. The wrong rail

Testnet in production, USDT where the seller expects USDC, the wrong chain. The payment “works”
and the money is unusable.

**In the logs:** network, asset and payee fields that do not match the service's published terms.
**The control:** assert network, asset and payee before signing; fail closed, not “best effort”.

## 7. The charge without a receipt

The settlement exists, but nothing binds it to what was bought: no tool name, no price, no balance
before and after, no charge id the buyer can verify.

**In the logs:** transfers with no matching receipt record.
**The control:** a receipt per action — tool, price, asset, network, payee, tx hash, usage, and the
hash of the artifact or action it paid for — so a dispute can be settled from evidence.

## Run the audit yourself

Export one month of calls with: timestamp, tool, quote, settled amount, status, tx hash and refund.
Join the quote and settlement rows, count duplicates, compare amounts, and list failed-but-billed
calls with no refund. The output is usually shorter than expected: a handful of patterns repeated
across many calls.

The paid version of this — one month of logs, five working days, a written report with row numbers
and a fix order — is the Agent Spend Audit ($199, USDC on Base):
https://mrpkk.github.io/agent-trust-scan/audit/

The static scanner and the demo (3/100 → 100/100) are here:
https://github.com/mrpkk/agent-trust-scan
