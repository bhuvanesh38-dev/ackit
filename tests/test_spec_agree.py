"""SPEC section 9, `RULE_TEXT`, `DEFAULT_SEVERITY` and the tests' CASES list the same rule codes, with the same default severity, in code order
(kit rule spec-registry-tests-agree). `report()` prints the comparison."""
import re
from pathlib import Path

from ackit.validate import DEFAULT_SEVERITY, RULE_TEXT

ROOT = Path(__file__).parent.parent


def spec_rows() -> list[tuple[str, str, str]]:
    text = (ROOT / "SPEC.md").read_text()
    sec = text.split("## 9. Validation rules")[1].split("\n## 10.")[0]
    return [(m.group(1), m.group(2), m.group(3)) for m in re.finditer(r"^\| (ACF\d{3}) \| (\w+) \| (.*) \|$", sec, re.M)]


def report() -> dict:
    from test_validate import CASES
    rows = spec_rows()
    spec = [c for c, _s, _t in rows]
    return {"code": sorted(RULE_TEXT), "severity": sorted(DEFAULT_SEVERITY), "tests": sorted(CASES), "spec": spec,
            "spec_in_order": spec == sorted(spec), "spec_duplicates": sorted({c for c in spec if spec.count(c) > 1}),
            "severity_differs": sorted(c for c, s, _t in rows if DEFAULT_SEVERITY.get(c) != ("warn" if s == "warn" else s))}


def test_the_four_lists_agree():
    r = report()
    assert r["code"] == r["severity"] == r["tests"] == sorted(set(r["spec"]))


def test_spec_rows_are_in_code_order_without_duplicates():
    r = report()
    assert r["spec_in_order"] and not r["spec_duplicates"]


def test_spec_default_severity_matches_the_code():
    assert report()["severity_differs"] == []
