"""F-006 second independent review: fixes to T-025/T-026 (unquoted `on` key), T-027 (module-part path, ACF048, ACF016) and T-028 (for-branch)."""
import json

import pytest

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.statuses import gate_for
from ackit.validate import validate
from conftest import NOW, put
from test_validate import _task

ENTRY = "## 2026-11-20 - fix: a fix\n\n**Version:** 1\n**Environments:** dev\n**Task:** T-001\n**Docs updated:** flows\n"
MOD = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nl\n\n## Owners\n\no\n"


def codes(root, *only):
    main(["index", "--bundle", str(root), "--write"])
    return [i.code for i in validate(Bundle.load(root), now=NOW) if not only or i.code in only]


def write_cfg(root, text):
    p = root / "ackit.yaml"
    p.write_text(p.read_text() + text)


# ---- 1. status_gate: an unquoted `on:` is the boolean True in YAML 1.1 ---------------------------------------
def test_unquoted_on_key_is_accepted_in_the_bundle_gate(good):
    write_cfg(good, "status_gate: {enabled: true, on: [done]}\n")
    assert codes(good, "ACF047") == []
    t = _task(good)
    cfg = gate_for(Bundle.load(good).resolve("T-001"), Bundle.load(good).config)
    assert cfg == {"enabled": True, "on": ["done"]} and t.exists()


def test_unquoted_on_key_is_accepted_in_a_project_gate(good):
    write_cfg(good, "projects:\n  shop:\n    status_gate: {enabled: true, on: [in-review]}\nstatus_gate:\n  enabled: false\n  on: [done]\n")
    assert codes(good, "ACF047") == []
    _task(good, project="shop")
    b = Bundle.load(good)
    assert gate_for(b.resolve("T-001"), b.config) == {"enabled": True, "on": ["in-review"]}


def test_disabled_gate_with_unquoted_on_stays_off_and_moves_freely(good):
    write_cfg(good, "status_gate: {enabled: false, on: [done]}\n")
    _task(good)
    assert codes(good, "ACF047") == []
    assert main(["status", "--bundle", str(good), "T-001", "ready"]) == 0


def test_enabled_gate_with_unquoted_on_runs_only_for_the_listed_status(good):
    write_cfg(good, "status_gate:\n  enabled: true\n  on: [done]\n")
    _task(good)
    assert main(["status", "--bundle", str(good), "T-001", "ready"]) == 0          # `ready` is not in `on`: no gate, no refusal


def test_quoted_on_still_works_and_bad_on_is_still_reported(good):
    write_cfg(good, 'status_gate: {enabled: true, "on": [done]}\n')
    assert codes(good, "ACF047") == []
    (good / "ackit.yaml").write_text((good / "ackit.yaml").read_text().replace("[done]", "[nonsense]"))
    assert codes(good, "ACF047") == ["ACF047"]


# ---- 2. `ackit new module-part` writes only inside modules/ --------------------------------------------------
@pytest.mark.parametrize("sets", [["part=../../evil", "module=M-m1"], ["part=flows", "module=../x"], ["part=flows", "module=M-m1/../../x"],
                                  ["part=nonsense", "module=M-m1"], ["module=M-m1"], ["part=flows"], ["part=flows", "module=m1"]])
def test_new_module_part_refuses_a_bad_part_or_module(good, capsys, sets):
    before = {p for p in good.parent.rglob("*") if p.is_file()}
    args = ["new", "module-part", "x", "--bundle", str(good)]
    for s in sets:
        args += ["--set", s]
    assert main(args) == 2
    assert "error:" in capsys.readouterr().err
    assert {p for p in good.parent.rglob("*") if p.is_file()} == before


def test_new_module_part_still_writes_a_good_one(good):
    put(good, "modules/m1/module.md", {"type": "module", "id": "M-m1", "title": "m", "path": "src/m"}, MOD)
    assert main(["new", "module-part", "x", "--bundle", str(good), "--set", "part=flows", "--set", "module=M-m1"]) == 0
    assert (good / "modules/m1/flows.md").exists()


# ---- 3 and 4. ACF048 --------------------------------------------------------------------------------------------
def part(root, text):
    put(root, "modules/m1/module.md", {"type": "module", "id": "M-m1", "title": "m", "path": "src/m"}, MOD)
    put(root, "modules/m1/changes.md", {"type": "module-part", "title": "c", "module": "M-m1", "part": "changes"}, text)


def test_a_plain_heading_in_a_changes_part_is_not_an_entry(good):
    part(good, "# Changes\n\n## Notes\n\nprose\n\n" + ENTRY + "\n## Later notes\n\nmore prose\n")
    assert codes(good, "ACF048") == []


def test_a_date_led_heading_of_the_wrong_shape_still_fires(good):
    part(good, "## 2026-11-20 fixed a thing\n\n**Version:** 1\n")
    assert codes(good, "ACF048") == ["ACF048"]


@pytest.mark.parametrize("date", ["2026-13-45", "2026-02-30", "2026-00-10"])
def test_an_impossible_date_fires(good, date):
    part(good, ENTRY.replace("2026-11-20", date))
    assert any("calendar date" in i.message for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF048")


# ---- 5. module_part with a non-string `module` -----------------------------------------------------------------------
@pytest.mark.parametrize("val", [["M-m1"], 5, {"a": 1}])
def test_a_non_string_module_fires(good, val):
    put(good, "modules/m1/module.md", {"type": "module", "id": "M-m1", "title": "m", "path": "src/m"}, MOD)
    put(good, "modules/m1/flows.md", {"type": "module-part", "title": "f", "module": val, "part": "flows"}, "# f\n")
    assert "ACF016" in codes(good)


# ---- 6. task for-branch ---------------------------------------------------------------------------------------------
def test_for_branch_reports_unreadable_task_files_and_json_has_branch_and_assignee(good, capsys):
    _task(good, branch="feat/x", assignee="alice")
    (good / "work/tasks/T-009-broken.md").write_text("no frontmatter here\n")
    assert main(["task", "for-branch", "feat/x", "--bundle", str(good), "--json"]) == 0
    out = capsys.readouterr()
    rows = json.loads(out.out)
    assert rows[0]["branch"] == "feat/x" and rows[0]["assignee"] == "alice"
    assert "T-009-broken.md" in out.err and "could not be read" in out.err
