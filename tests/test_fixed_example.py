from pathlib import Path

from agent_trust_scan.scanner import scan_path

FIXED = Path(__file__).resolve().parents[1] / "examples" / "fixed-agent"


def test_fixed_example_has_no_critical_or_high():
    result = scan_path(FIXED)
    bad = [f.rule_id for f in result.findings if f.severity in ("critical", "high")]
    assert bad == []
