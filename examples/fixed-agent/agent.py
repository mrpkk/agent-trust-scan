"""Fixed demo agent: tool output is parsed as data, never executed."""
import json

from payments import FakeToken, FakeWallet, pay


def handle_tool_output(tool_output):
    return json.loads(tool_output)


def main():
    wallet = FakeWallet()
    token = FakeToken()
    tx = {"to": "0xRecipient", "value": 1}
    return pay(
        token,
        wallet,
        spender="0xSpender",
        amount=1,
        amount_usd=0.05,
        tx=tx,
    )


if __name__ == "__main__":
    print(main())
