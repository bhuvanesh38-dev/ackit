"""F-006 / T-027: module fields, folder modules, module parts, the part templates and the changes-entries rule ACF048."""
import pytest

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.scaffold import split_frontmatter
from ackit.validate import validate
from conftest import NOW, put

MODULE_BODY = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nl\n\n## Owners\n\no\n"
PARTS = ["architecture", "flows", "interfaces", "data", "dependencies", "environments", "rules-and-traps", "changes"]
ENTRY = "## 2026-11-20 - fix: a fix\n\n**Version:** 1\n**Environments:** dev\n**Task:** T-001\n**Docs updated:** flows\n"


def issues(root, *codes):
    main(["index", "--bundle", str(root), "--write"])
    return [i for i in validate(Bundle.load(root), now=NOW) if not codes or i.code in codes]


def folder_module(root, slug="m1", **over):
    meta = {"type": "module", "id": f"M-{slug}", "title": slug, "path": f"src/{slug}"}
    meta.update(over)
    return put(root, f"modules/{slug}/module.md", meta, MODULE_BODY)


def part(root, name, slug="m1", body="# p\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n", **over):
    meta = {"type": "module-part", "title": name, "module": f"M-{slug}", "part": name}
    meta.update(over)
    return put(root, f"modules/{slug}/{name}.md", meta, body)


def test_folder_module_with_parts_is_clean(good):
    folder_module(good)
    for n in PARTS[:-1]:
        part(good, n)
    part(good, "changes", body="# c\n\n" + ENTRY + "\n## Known\n\nnone\n\n## Unknown\n\nnone\n")
    assert issues(good) == []


def test_module_fields_and_path_list(good):
    folder_module(good, "base")
    folder_module(good, "m1", parent="M-base", project="shop", layer="service", path=["src/a", "src/b"])
    assert issues(good, "ACF004", "ACF016", "ACF029", "ACF047") == []
    d = Bundle.load(good).resolve("M-m1")
    assert d.meta["path"] == ["src/a", "src/b"] and d.meta["layer"] == "service"


@pytest.mark.parametrize("bad", [[], "", ["a", ""], ["a", 3], 5, {"a": 1}])
def test_bad_path_shape(good, bad):
    folder_module(good, path=bad)
    assert {i.code for i in issues(good, "ACF004", "ACF029")} & {"ACF004", "ACF029"}


def test_one_file_module_still_works(good):
    put(good, "modules/solo.md", {"type": "module", "id": "M-solo", "title": "solo", "path": "src/solo"}, MODULE_BODY)
    assert issues(good) == []


def test_folder_module_folder_must_match_id(good):
    put(good, "modules/other/module.md", {"type": "module", "id": "M-m1", "title": "m", "path": "x"}, MODULE_BODY)
    assert issues(good, "ACF016")
    folder_module(good, "m2")
    assert not [i for i in issues(good, "ACF016") if "m2" in i.path]


def test_module_requires_the_new_sections(good):
    put(good, "modules/old.md", {"type": "module", "id": "M-old", "title": "o", "path": "x"},
        "## Responsibility\n\nr\n\n## Public surface\n\np\n\n## Dependencies\n\nd\n\n## Owners\n\no\n")
    missing = [i.message for i in issues(good, "ACF005")]
    assert any("'Scope'" in m for m in missing) and any("'Known'" in m for m in missing) and any("'Limitations'" in m for m in missing)


def test_part_file_name_must_be_the_part(good):
    folder_module(good)
    put(good, "modules/m1/notes.md", {"type": "module-part", "title": "n", "module": "M-m1", "part": "flows"})
    assert any("flows.md" in i.message for i in issues(good, "ACF016"))


def test_part_must_sit_in_its_modules_folder(good):
    folder_module(good)
    put(good, "modules/elsewhere/flows.md", {"type": "module-part", "title": "n", "module": "M-m1", "part": "flows"})
    assert issues(good, "ACF016")
    put(good, "modules/solo.md", {"type": "module", "id": "M-solo", "title": "solo", "path": "x"}, MODULE_BODY)
    put(good, "modules/solo/data.md", {"type": "module-part", "title": "d", "module": "M-solo", "part": "data"})
    assert any("solo" in i.path for i in issues(good, "ACF016"))


def test_part_needs_a_known_part_and_a_module(good):
    folder_module(good)
    part(good, "flows", part="mystery")
    assert issues(good, "ACF026")
    put(good, "modules/m1/data.md", {"type": "module-part", "title": "d", "module": "M-nope", "part": "data"})
    assert any("data.md" in i.path for i in issues(good, "ACF018"))


@pytest.mark.parametrize("typ,meta,body", [
    ("decision", {"id": "ADR-0002", "status": "proposed", "date": "2026-01-01"}, "## Context\n\nc\n\n## Options\n\n1. a\n2. b\n\n## Decision\n\nd\n\n## Why\n\nw\n\n## Consequences\n\nc"),
    ("rule", {"id": "R-x", "severity": "advisory"}, "## Rule\n\nx\n\n## Why\n\ny\n\n## How to check\n\nz"),
    ("incident", {"id": "INC-001", "status": "open", "severity": "low"}, "## Symptom\n\ns\n\n## Cause\n\nc\n\n## Fix\n\nf\n\n## Checks\n\nc\n\n## Follow-ups\n\nf"),
    ("ticket-resolution", {"description": "d", "resolution_type": 3, "tickets": ["X-1"]}, "## Quick summary\n\nq"),
    ("test-evidence", {"item": "T-001", "result": "pass"}, "## Commands\n\nc\n\n## Results\n\nr\n\n## Coverage\n\nc"),
])
def test_modules_reference_on_the_five_types(good, typ, meta, body):
    folder_module(good)
    put(good, "x/a.md", {"type": typ, "title": "a", "modules": ["M-m1"], **meta}, body)
    assert not [i for i in issues(good, "ACF018") if "x/a.md" == i.path and "modules" in i.message]
    put(good, "x/b.md", {"type": typ, "title": "b", "modules": ["M-gone"], **meta}, body)
    assert [i for i in issues(good, "ACF018") if i.path == "x/b.md"]


# ---- ACF048
def test_changes_part_passes_and_fires(good):
    folder_module(good)
    part(good, "changes", body="# c\n\n" + ENTRY + "\n## 2026-11-01 - port: older\n\n**Version:** 1\n**Environments:** a\n**Task:** T-1\n**Docs updated:** none\n")
    assert issues(good, "ACF048") == []


@pytest.mark.parametrize("body,needle", [
    ("## 2026-11-20 - tweak: x\n\n**Version:** 1\n**Environments:** e\n**Task:** t\n**Docs updated:** d\n", "kind 'tweak'"),
    ("## 2026-11-20 whenever\n\ntext\n", "must be"),
    ("## 2026-11-20 - fix: x\n\n**Version:** 1\n**Environments:** e\n**Docs updated:** d\n", "**Task:**"),
    ("## 2026-11-01 - fix: old\n\n**Version:** 1\n**Environments:** e\n**Task:** t\n**Docs updated:** d\n\n" + ENTRY, "newest first"),
])
def test_changes_part_violations(good, body, needle):
    folder_module(good)
    part(good, "changes", body="# c\n\n" + body)
    assert any(needle in i.message for i in issues(good, "ACF048"))


def test_one_file_module_changes_section(good):
    ok = MODULE_BODY + "\n## Changes\n\n### 2026-11-20 - enhance: x\n\n**Version:** 1\n**Environments:** e\n**Task:** t\n**Docs updated:** d\n"
    put(good, "modules/solo.md", {"type": "module", "id": "M-solo", "title": "solo", "path": "x"}, ok)
    assert issues(good, "ACF048") == []
    bad = MODULE_BODY + "\n## Changes\n\n### 2026-11-20 - fixed it\n\ntext\n\n### 2026-11-01 - fix: older\n\n**Version:** 1\n\n### 2026-11-21 - fix: later\n\n**Version:** 1\n"
    put(good, "modules/solo.md", {"type": "module", "id": "M-solo", "title": "solo", "path": "x"}, bad)
    msgs = [i.message for i in issues(good, "ACF048")]
    assert any("must be" in m for m in msgs) and any("lacks" in m for m in msgs) and any("newest first" in m for m in msgs)


def test_module_without_a_changes_section_is_not_checked(good):
    put(good, "modules/solo.md", {"type": "module", "id": "M-solo", "title": "solo", "path": "x"}, MODULE_BODY)
    assert issues(good, "ACF048") == []


# ---- templates and ackit new / init
@pytest.mark.parametrize("name", PARTS)
def test_every_part_has_a_template_and_new_places_it(good, name):
    folder_module(good)
    assert main(["new", "--bundle", str(good), "module-part", f"{name} of m1", "--set", "module=M-m1", "--set", f"part={name}", "--no-guide"]) == 0
    path = good / "modules/m1" / f"{name}.md"
    meta, body, _ = split_frontmatter(path.read_text())
    assert meta["part"] == name and meta["module"] == "M-m1"
    assert body.strip().startswith(f"# {name} of m1") and len(body.strip().splitlines()) > 2        # its own template, not the generic one
    assert issues(good) == []


def test_module_template_has_the_five_sections_and_tests(tmp_path):
    from ackit.scaffold import new_doc
    p = new_doc(tmp_path, "module", "Payments", ident="M-payments", extras={"path": "src/pay"}, guide=False)
    heads = [l for l in p.read_text().splitlines() if l.startswith("## ")]
    assert heads == ["## Scope", "## Known", "## Unknown", "## Limitations", "## Tests", "## Owners"]


def test_init_drafts_modules_with_the_new_template(java_repo, tmp_path):
    from ackit.init import init_bundle
    init_bundle(java_repo, java_repo / "context", answers={"owner": "alice", "purpose": "Demo", "size": "large"}, now=NOW)
    mods = sorted((java_repo / "context/modules").glob("*.md"))
    assert mods
    for m in mods:
        meta, body, _ = split_frontmatter(m.read_text())
        assert meta["status"] == "draft" and "## Scope" in body and "## Known" in body and "## Responsibility" not in body
    assert [i for i in issues(java_repo / "context") if i.severity == "error"] == []


# ---- F-007 / T-037: template text (tests, defects as issues, doc disagreements, per-environment configuration)
def test_module_template_guides_tests_and_defects_as_issues(tmp_path):
    from ackit.scaffold import new_doc
    text = new_doc(tmp_path, "module", "Payments", ident="M-payments", extras={"path": "src/pay"}, guide=False).read_text()
    assert "## Tests" in text and "known product defect is an issue (`I-...`)" in text


def test_rules_and_traps_part_has_doc_disagreements_and_environments_names_configuration(good):
    folder_module(good)
    for name in ("rules-and-traps", "environments"):
        assert main(["new", "--bundle", str(good), "module-part", f"{name} of m1", "--set", "module=M-m1", "--set", f"part={name}", "--no-guide"]) == 0
    traps = (good / "modules/m1/rules-and-traps.md").read_text()
    assert "## Rules" in traps and "## Traps" in traps and "## Doc disagreements" in traps and "linking the issue (`I-...`)" in traps
    assert "Configuration that differs per environment" in (good / "modules/m1/environments.md").read_text()


def test_new_module_and_parts_validate_strict_in_a_fresh_bundle(good):
    assert main(["new", "--bundle", str(good), "module", "Payments", "--set", "path=src/pay"]) == 0
    (good / "modules/payments").mkdir()
    (good / "modules/payments.md").rename(good / "modules/payments/module.md")
    for name in PARTS[:-1]:
        assert main(["new", "--bundle", str(good), "module-part", f"{name} of payments", "--set", "module=M-payments", "--set", f"part={name}"]) == 0
    main(["index", "--bundle", str(good), "--write"])
    assert main(["validate", str(good), "--strict"]) == 0


def test_spec_states_the_defect_as_issue_rule():
    from pathlib import Path
    spec = (Path(__file__).parent.parent / "SPEC.md").read_text()
    assert "A known product defect is an issue (`I-...`) that the module's `Limitations` links" in spec
