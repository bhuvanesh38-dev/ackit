"""F-007 / T-039, T-044: the living text describes any orchestrator, not one product, and the integration guide is folded into ADOPTION; the package version is 2.0.0 while the ACF format stays 2.0."""
import re
from pathlib import Path

import ackit

ROOT = Path(__file__).parent.parent
LIVING = ["README.md", "SPEC.md", "src/ackit/registry.py"]


def test_living_text_names_no_orchestrator_product():
    for f in LIVING:
        assert "the orchestrator" not in (ROOT / f).read_text().lower(), f
    assert "the orchestrator" not in (ROOT / "docs/index.md").read_text().lower()   # REV-T-036-039 finding 3
    assert not (ROOT / "docs/ORCHESTRATOR-INTEGRATION.md").exists()                 # T-044: folded into ADOPTION section 11
    assert "## 11. Driving the kit from a tool" in (ROOT / "docs/ADOPTION.md").read_text()
    assert "an orchestrator" in (ROOT / "README.md").read_text() and "an orchestrator's yaml adapter" in (ROOT / "SPEC.md").read_text()


def test_version_is_2_0_0_everywhere_and_format_stays_2_0():
    assert ackit.__version__ == "2.0.0" and ackit.ACF_VERSION == "2.0"
    assert 'version = "2.0.0"' in (ROOT / "pyproject.toml").read_text()
    assert "ACF 2.0" in (ROOT / "pyproject.toml").read_text() and "ACF 1." not in (ROOT / "pyproject.toml").read_text()  # REV-T-036-039 finding 2


def test_changelog_heading_is_dated():
    assert re.search(r"^## 2\.0\.0 - \d{4}-\d{2}-\d{2}", (ROOT / "docs/CHANGELOG.md").read_text(), re.M)
