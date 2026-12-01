"""Fixes of the final release review of F-007 (REV-F-007-acf-2-0-release): closed items with no history, migrate failures,
`new module-part` on a one-file module, ACF054 needs a final record, malformed `ackit.yaml` shapes."""
import datetime as dt
import json
import pathlib

import pytest
import yaml

from ackit.bundle import Bundle, split_frontmatter
from ackit.cli import main
from ackit.migrate import migrate
from ackit.scaffold import write_index
from ackit.validate import validate
from conftest import NOW, put
from test_migrate import AT, OLD_TASK, fm, old_bundle, snapshot


def hand_closed(good, ident="T-003", **over):
    """A 1.1-style task closed by hand: status done, no `history` at all."""
    meta = {"type": "task", "id": ident, "title": "Hand closed", "status": "done", "feature": "F-001", "description": "d"}
    return put(good, f"work/tasks/{ident}-hand.md", {**meta, **over}, OLD_TASK)


def errors(good, *codes):
    return [(i.code, i.path) for i in validate(Bundle.load(good), now=NOW) if i.severity != "info" and (not codes or i.code in codes)]


def migrated_bundle(good):
    old_bundle(good)
    hand_closed(good)
    migrate(good, now=AT)
    write_index(Bundle.load(good))
    return good


# ---------------------------------------------------------------- Major 1
def test_hand_closed_task_migrates_to_strict_zero(good):
    migrated_bundle(good)
    rec = fm(good / "index.md")["migrated"]
    assert rec["closed_without_history"] == ["T-003"]                      # T-002 has a history, T-001 is open
    issues = validate(Bundle.load(good), now=NOW)
    assert [(i.code, i.path) for i in issues] == []                         # strict: no error and no warning


def test_closed_issue_without_history_is_listed_too(good):
    old_bundle(good)
    put(good, "work/issues/I-001-x.md", {"type": "issue", "id": "I-001", "title": "x", "status": "done", "description": "d"},
        "## Reproduction\n\nr\n\n## Cause\n\nc\n\n## Fix\n\nf\n")
    assert migrate(good, now=AT).closed_without_history == ["I-001"]


def test_no_key_when_there_are_none(good):
    old_bundle(good)
    migrate(good, now=AT)
    assert "closed_without_history" not in fm(good / "index.md")["migrated"]


def test_task_closed_by_hand_after_migration_is_not_exempt(good):
    migrated_bundle(good)
    hand_closed(good, "T-004")
    codes = {c for c, p in errors(good) if "T-004" in p}
    assert {"ACF005", "ACF054"} <= codes
    assert not [e for e in errors(good) if "T-003" in e[1]]


def test_exemption_ends_when_the_tool_dates_a_move_after_the_migration(good):
    migrated_bundle(good)
    p = good / "work/tasks/T-003-hand.md"
    meta, body, _ = split_frontmatter(p.read_text())
    meta["history"] = [{"status": "done", "at": "2026-12-01T00:00:00Z", "by": "agent/x"}]      # after migrated.at (2026-11-28)
    meta["status"] = "done"
    put(good, "work/tasks/T-003-hand.md", meta, body)
    assert any("T-003" in p for _c, p in errors(good, "ACF054"))


@pytest.mark.parametrize("bad", [5, "T-003", {"a": 1}, [1, None, "", ["T-003"]], True])
def test_malformed_closed_without_history_is_ignored_without_a_crash(good, bad):
    migrated_bundle(good)
    ix = good / "index.md"
    meta, body, _ = split_frontmatter(ix.read_text())
    meta["migrated"]["closed_without_history"] = bad
    ix.write_text("---\n" + yaml.safe_dump(meta, sort_keys=False) + "---\n" + body)
    assert any("T-003" in p for _c, p in errors(good, "ACF054"))               # not exempt, and nothing raised
    assert main(["validate", str(good)]) in (0, 1)


def test_second_run_and_index_write_keep_the_list(good, capsys):
    migrated_bundle(good)
    snap = snapshot(good)
    rep = migrate(good, now=AT + dt.timedelta(days=3))
    assert rep.already and snapshot(good) == snap
    assert main(["index", "--bundle", str(good), "--write"]) == 0
    assert fm(good / "index.md")["migrated"]["closed_without_history"] == ["T-003"]
    assert main(["index", "--bundle", str(good), "--write"]) == 0               # twice
    assert fm(good / "index.md")["migrated"]["closed_without_history"] == ["T-003"]


def test_dry_run_json_and_text_report_the_list(good, capsys):
    old_bundle(good)
    hand_closed(good)
    snap = snapshot(good)
    assert main(["migrate", "--bundle", str(good), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "1 closed item(s) have no history" in out and "T-003" in out and snapshot(good) == snap
    assert main(["migrate", "--bundle", str(good), "--dry-run", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["closed_without_history"] == ["T-003"]


# ---------------------------------------------------------------- Minor 6 and 7
def test_write_failure_is_a_message_and_exit_2(good, monkeypatch, capsys):
    old_bundle(good)
    real = pathlib.Path.write_bytes
    written = []

    def boom(self, data):
        if self.name == "T-001-open.md":
            raise PermissionError(13, "Permission denied")
        written.append(self.name)
        return real(self, data)
    monkeypatch.setattr(pathlib.Path, "write_bytes", boom)
    assert main(["migrate", "--bundle", str(good)]) == 2
    err = capsys.readouterr().err
    assert "migration interrupted at work/tasks/T-001-open.md" in err and "run `ackit migrate` again" in err and "Traceback" not in err
    assert "index.md" not in written                                           # the root index goes last, so the bundle is still 1.x
    monkeypatch.setattr(pathlib.Path, "write_bytes", real)
    assert main(["migrate", "--bundle", str(good)]) == 0                       # the rerun completes
    assert fm(good / "index.md")["acf_version"] == "2.0"


def test_unreadable_file_is_listed_for_a_person(good, capsys):
    old_bundle(good)
    (good / "work/tasks/T-009-bad.md").write_text("---\ntitle: [unclosed\n---\n\nbody\n")
    (good / "work/tasks/T-010-nofm.md").write_text("no frontmatter here\n")
    assert main(["migrate", "--bundle", str(good)]) == 1
    out = capsys.readouterr().out
    assert "T-009-bad.md" in out and "T-010-nofm.md" in out and "cannot be read" in out
    assert fm(good / "index.md")["acf_version"] == "2.0"                       # the rest was still migrated


# ---------------------------------------------------------------- Minor 8
def test_new_module_part_on_a_one_file_module_is_refused(good, capsys):
    put(good, "modules/core.md", {"type": "module", "id": "M-core", "title": "Core", "path": "src"},
        "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n\n## Owners\n\nme\n")
    assert main(["new", "module-part", "Flows", "--bundle", str(good), "--set", "module=M-core", "--set", "part=flows"]) == 2
    err = capsys.readouterr().err
    assert "one-file module" in err and "modules/core/module.md" in err
    assert not (good / "modules/core").exists()


def test_new_module_part_on_a_folder_module_still_works(good):
    put(good, "modules/core/module.md", {"type": "module", "id": "M-core", "title": "Core", "path": "src"},
        "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n\n## Owners\n\nme\n")
    assert main(["new", "module-part", "Flows", "--bundle", str(good), "--set", "module=M-core", "--set", "part=flows"]) == 0
    assert (good / "modules/core/flows.md").exists()


# ---------------------------------------------------------------- Minor 11
def test_acf054_needs_a_final_record_not_a_draft(good):
    from test_knowledge_close import DONE, codes, evidence, task
    task(good, **DONE)
    p = evidence(good)
    meta, body, _ = split_frontmatter(p.read_text())
    meta["status"] = "draft"
    put(good, "evidence/EV-T-001-x.md", meta, body)
    assert codes(good, "ACF054") == ["ACF054"]
    meta["status"] = "final"
    put(good, "evidence/EV-T-001-x.md", meta, body)
    assert codes(good, "ACF054") == []


# ---------------------------------------------------------------- Minor 18
@pytest.mark.parametrize("key,value,code", [
    ("status_sets", 5, "ACF046"), ("status_sets", ["a"], "ACF046"), ("status_sets", "x", "ACF046"), ("status_sets", True, "ACF046"),
    ("types", 5, "ACF029"), ("types", {"a": 1}, "ACF029"), ("types", ["a"], "ACF029"), ("types", "x", "ACF029"),
    ("severity", 5, "ACF029"), ("severity", ["ACF008"], "ACF029"), ("severity", "x", "ACF029"),
    ("agents_md_max_lines", {}, "ACF013"), ("agents_md_max_lines", "x", "ACF013"), ("agents_md_max_lines", ["1"], "ACF013"),
    ("agents_md_max_lines", True, "ACF013"), ("agents_md_max_lines", 0, "ACF013"), ("agents_md_max_lines", 1.5, "ACF013")])
def test_wrong_shaped_config_is_an_error_not_a_traceback(good, key, value, code, capsys):
    cfg = good / "ackit.yaml"
    c = yaml.safe_load(cfg.read_text()) or {}
    c[key] = value
    cfg.write_text(yaml.safe_dump(c))
    assert (code, "ackit.yaml") in errors(good, code)
    for argv in (["validate", str(good)], ["board", "--bundle", str(good)], ["backlog", "--bundle", str(good)], ["new", "task", "T", "--bundle", str(good)],
                 ["migrate", "--bundle", str(good), "--dry-run"], ["index", "--bundle", str(good)]):
        main(argv)                                                              # none raises
    assert "Traceback" not in capsys.readouterr().err


def test_right_shaped_config_gives_no_shape_error(good):
    cfg = good / "ackit.yaml"
    c = yaml.safe_load(cfg.read_text()) or {}
    c.update({"severity": {"ACF008": "off"}, "agents_md_max_lines": 200, "types": {"task": None}, "status_sets": {}})
    cfg.write_text(yaml.safe_dump(c))
    assert [e for e in errors(good) if e[1] == "ackit.yaml"] == []


# ---- `ackit new module --folder` (the way to a module that can have parts; found by the final container smoke run) ----
def test_new_module_folder_then_part(tmp_path):
    from ackit.cli import main
    from ackit.init import init_bundle
    b = tmp_path / "ctx"
    init_bundle(tmp_path, b, answers={"owner": "alice", "purpose": "Demo"})
    assert main(["new", "module", "Pay", "--bundle", str(b), "--folder"]) == 0
    assert (b / "modules" / "pay" / "module.md").is_file()
    assert main(["new", "module-part", "Pay flows", "--bundle", str(b), "--set", "part=flows", "--set", "module=M-pay"]) == 0
    assert (b / "modules" / "pay" / "flows.md").is_file()


def test_new_module_refuses_an_id_the_bundle_has(tmp_path, capsys):
    """A one-file and a folder module of the same slug would share one id (release review, finding 2)."""
    from ackit.cli import main
    from ackit.init import init_bundle
    b = tmp_path / "ctx"
    init_bundle(tmp_path, b, answers={"owner": "alice", "purpose": "Demo"})
    assert main(["new", "module", "Dup", "--bundle", str(b)]) == 0
    assert main(["new", "module", "Dup", "--bundle", str(b), "--folder"]) == 2
    assert "M-dup already exists" in capsys.readouterr().err
    assert not (b / "modules" / "dup").exists()
    assert main(["new", "module", "Pay", "--bundle", str(b), "--folder"]) == 0
    assert main(["new", "module", "Pay", "--bundle", str(b)]) == 2
    assert not (b / "modules" / "pay.md").exists()


def test_folder_flag_is_only_for_a_module(tmp_path):
    from ackit.cli import main
    from ackit.init import init_bundle
    b = tmp_path / "ctx"
    init_bundle(tmp_path, b, answers={"owner": "alice", "purpose": "Demo"})
    assert main(["new", "task", "T", "--bundle", str(b), "--folder"]) == 2
