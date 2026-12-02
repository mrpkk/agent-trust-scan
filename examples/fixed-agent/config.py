"""Demo config for the fixed agent: no secrets in code, x402 on mainnet, price above the rail cost."""
import os

# Loaded from the environment; never commit the key, never paste it into a prompt.
PRIVATE_KEY = os.environ["AGENT_PRIVATE_KEY"]

X402_ENABLED = 1
X402_NETWORK = "eip155:8453"  # Base mainnet, not Sepolia
X402_PRICE = 0.05  # above the ~$0.002 rail cost

SPEND_LIMIT_PER_CALL_USD = 5.0
SPEND_LIMIT_DAILY_USD = 20.0
HUMAN_APPROVAL_ABOVE_USD = 2.0
KILL_SWITCH_FILE = os.environ.get("AGENT_KILL_SWITCH_FILE", "")
AUDIT_LOG = os.environ.get("AGENT_AUDIT_LOG", "audit.jsonl")
