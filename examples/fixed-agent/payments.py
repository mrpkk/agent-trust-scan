"""Payment path with a policy boundary outside the model.

Demo only: FakeToken and FakeWallet stand in for a chain client. The order of
checks is the point: policy -> exact approval -> send -> receipt -> audit.
"""
import json
import os
import time
from dataclasses import dataclass

import config


class PolicyError(Exception):
    """The payment was stopped before anything was signed."""


@dataclass
class FakeReceipt:
    status: int
    tx_hash: str


class FakeToken:
    def approve(self, spender, amount):
        return {"spender": spender, "amount": amount}


class FakeWallet:
    def send_transaction(self, tx):
        return "0x" + "ab" * 32

    def wait_for_receipt(self, tx_hash):
        return FakeReceipt(status=1, tx_hash=tx_hash)


def kill_switch_active():
    return bool(config.KILL_SWITCH_FILE) and os.path.exists(config.KILL_SWITCH_FILE)


def read_audit():
    if not os.path.exists(config.AUDIT_LOG):
        return []
    with open(config.AUDIT_LOG, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_audit(row):
    with open(config.AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def check_spend(amount_usd, *, approved=False):
    """Fail before signing: kill switch, per-call cap, human approval, daily cap."""
    if kill_switch_active():
        raise PolicyError("kill_switch is active")
    if amount_usd > config.SPEND_LIMIT_PER_CALL_USD:
        raise PolicyError(f"max_amount per call is {config.SPEND_LIMIT_PER_CALL_USD} USD")
    if amount_usd > config.HUMAN_APPROVAL_ABOVE_USD and not approved:
        raise PolicyError("human_approval required above the limit")
    spent_today = sum(
        row["amount_usd"] for row in read_audit()
        if row["ts"] >= time.time() - 86400
    )
    if spent_today + amount_usd > config.SPEND_LIMIT_DAILY_USD:
        raise PolicyError("daily_limit reached")


def verify_payment(receipt, *, expected_tx_hash):
    """A 200 response is not a payment: check the receipt and the tx hash."""
    if receipt.status != 1:
        raise PolicyError("transaction failed; nothing was settled")
    if receipt.tx_hash != expected_tx_hash:
        raise PolicyError("receipt does not match the transaction")
    return True


def pay(token, wallet, *, spender, amount, amount_usd, tx, approved=False):
    check_spend(amount_usd, approved=approved)
    token.approve(spender, amount)  # exact amount; never an unlimited approval
    tx_hash = wallet.send_transaction(tx)
    receipt = wallet.wait_for_receipt(tx_hash)
    verify_payment(receipt, expected_tx_hash=tx_hash)
    write_audit({
        "ts": time.time(),
        "spender": spender,
        "amount": amount,
        "amount_usd": amount_usd,
        "tx_hash": tx_hash,
        "approved": approved,
    })
    return tx_hash
