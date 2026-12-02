# Agent Trust Scan

**Target:** `examples/fixed-agent`  
**Score:** **100/100** — **PASS**  
**Files scanned:** 3 (skipped: 0)  
**Findings:** 0 critical · 0 high · 0 medium · 0 low

No findings from the static rules. This is not a clean bill of health: the scan does not execute code, test prompts, or review business logic.

## What this scan does not do

- It does not execute the agent, call its tools, or test prompt injection live.
- It does not prove exploitability; it points a human at places worth reviewing.
- It does not replace a smart-contract audit or a full threat model.
- It does not read secrets out of a vault; it only flags values in files.

## Limits of static evidence

A missing keyword does not mean a control is absent: limits may live in a policy service, an environment variable, or a database. A present keyword does not mean the control works. Treat every finding as a question to verify.

