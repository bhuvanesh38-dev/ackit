"""`ackit migrate` (F-006, D11): 1.x to 2.0 once, text-level edits, idempotent, dry run, history dates."""
import datetime as dt
import json
import re
import socket
import subprocess

import pytest
import yaml

from ackit.bundle import Bundle, split_frontmatter
from ackit.cli import main
from ackit.migrate import below_2_0, migrate, parse_version
from ackit.scaffold import write_index
from ackit.validate import validate
from conftest import NOW, put

AT = dt.datetime(2026, 11, 28, 12, 0, 0, tzinfo=dt.timezone.utc)
OLD_TASK = "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n"
FEAT = "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Design\n\nd\n\n## Plan\n\n1. p\n\n## Test plan\n\nt\n\nSee [the epic](/work/epics/E-001-first.md) and [other](../epics/E-002-second.md).\n"


def fm(path):
    return split_frontmatter(path.read_text())[0]


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def old_bundle(good):
    """A 1.4 bundle: two epics, features that name them, a module with the 1.4 `Responsibility`, an open task and a closed one."""
    ix = good / "index.md"
    ix.write_text(ix.read_text().replace('acf_version: "2.0"', 'acf_version: "1.4"'))
    put(good, "work/epics/E-001-first.md", {"type": "epic", "id": "E-001", "title": "First", "status": "in-progress", "history": ["draft", "in-progress"],
                                           "external_id": "PROJ-7"}, "## Goal\n\nDeliver the first thing.\n\n## Scope\n\ns\n\n## Success criteria\n\n- c\n\nSee [F-001](../features/F-001-a.md).\n")
    put(good, "work/epics/E-002-second.md", {"type": "epic", "id": "E-002", "title": "Second", "status": "draft", "description": "Own description"}, "## Goal\n\ng\n")
    put(good, "work/features/F-001-a.md", {"type": "feature", "id": "F-001", "title": "A", "status": "draft", "tier": "small", "description": "d", "epic": "E-001"}, FEAT)
    put(good, "work/features/F-002-b.md", {"type": "feature", "id": "F-002", "title": "B", "status": "draft", "tier": "small", "description": "d",
                                          "epic": ["E-001", "E-002"], "tracker_refs": [{"kind": "ticket", "key": "X-1"}]}, FEAT)
    put(good, "modules/core.md", {"type": "module", "id": "M-core", "title": "Core", "path": "src"}, "## Responsibility\n\nThe core.\n\n## Owners\n\nme\n")
    put(good, "work/tasks/T-001-open.md", {"type": "task", "id": "T-001", "title": "Open", "status": "draft", "feature": "F-001", "description": "d",
                                          "history": ["draft"]}, OLD_TASK)
    put(good, "work/tasks/T-002-closed.md", {"type": "task", "id": "T-002", "title": "Closed", "status": "done", "feature": "F-001", "description": "d",
                                            "history": ["draft", "ready", "in-progress", "in-review", "done"]}, OLD_TASK)
    return good


def test_version_helpers():
    assert parse_version("1.4") == (1, 4) and parse_version("2.0") == (2, 0) and parse_version("banana") is None and parse_version(None) is None
    assert below_2_0("1.10") and below_2_0("1.4") and not below_2_0("2.0") and not below_2_0("10.0") and not below_2_0("banana")


def test_index_write_does_not_upgrade_an_old_bundle(good):
    old_bundle(good)
    write_index(Bundle.load(good))
    assert fm(good / "index.md")["acf_version"] == "1.4"
    assert any(i.code == "ACF014" for i in validate(Bundle.load(good), now=NOW))


def test_migrate_root_index_and_epics(good):
    old_bundle(good)
    rep = migrate(good, now=AT)
    assert not rep.left and not rep.already
    m = fm(good / "index.md")
    assert m["acf_version"] == "2.0" and m["migrated"] == {"from": "1.4", "at": "2026-11-28T12:00:00Z"}
    # features: epic -> tracker_refs (external_id wins; a list is merged, existing refs kept)
    assert "epic" not in fm(good / "work/features/F-001-a.md") and fm(good / "work/features/F-001-a.md")["tracker_refs"] == [{"kind": "epic", "key": "PROJ-7"}]
    assert fm(good / "work/features/F-002-b.md")["tracker_refs"] == [{"kind": "ticket", "key": "X-1"}, {"kind": "epic", "key": "PROJ-7"}, {"kind": "epic", "key": "E-002"}]
    # epics: reference documents under reference/epics/, body kept, links updated
    assert not (good / "work/epics").exists()
    e1 = fm(good / "reference/epics/E-001-first.md")
    assert e1["type"] == "reference" and e1["former_type"] == "epic" and e1["former_id"] == "E-001" and e1["former_status"] == "in-progress"
    assert e1["former_history"] == ["draft", "in-progress"] and e1["description"] == "Deliver the first thing." and "id" not in e1 and "status" not in e1
    assert fm(good / "reference/epics/E-002-second.md")["description"] == "Own description"
    assert "## Success criteria" in (good / "reference/epics/E-001-first.md").read_text()
    assert "(../../work/features/F-001-a.md)" in (good / "reference/epics/E-001-first.md").read_text()
    assert "[the epic](/reference/epics/E-001-first.md) and [other](../../reference/epics/E-002-second.md)" in (good / "work/features/F-001-a.md").read_text()


def test_migrate_modules_and_tasks(good):
    old_bundle(good)
    closed = (good / "work/tasks/T-002-closed.md").read_bytes()
    migrate(good, now=AT)
    mod = (good / "modules/core.md").read_text()
    assert "## Scope\n\nThe core." in mod and "Responsibility" not in mod
    assert mod.index("## Known") < mod.index("## Unknown") < mod.index("## Limitations")
    t = (good / "work/tasks/T-001-open.md").read_text()
    assert t.rstrip().endswith("## Known\n\n## Unknown\n\n## Limitations") and "- a\n\n## Known" in t
    assert (good / "work/tasks/T-002-closed.md").read_bytes() == closed          # closed: untouched, exempt by the migrated date


def test_migrated_bundle_validates(good):
    old_bundle(good)
    migrate(good, now=AT)
    write_index(Bundle.load(good))
    errors = [i for i in validate(Bundle.load(good), now=NOW) if i.severity == "error"]
    assert not errors, errors
    assert fm(good / "index.md")["migrated"]["from"] == "1.4"          # `index --write` keeps the record


def test_only_the_keys_involved_change(good):
    old_bundle(good)
    p = good / "work/tasks/T-001-open.md"
    p.write_text(p.read_text().replace("history:", "# a comment kept as written\nhistory:"))
    other = good / "work/tasks/T-003-x.md"
    other.write_text("---\ntype: task\nid: T-003\ntitle: x\nstatus: draft\nfeature: F-001\nfuture_key: {a: 1}\ndescription: d\n---\n\n## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\n## Unknown\n\n## Limitations\n")
    before = other.read_bytes()
    migrate(good, now=AT)
    assert "# a comment kept as written" in p.read_text() and "future_key" in other.read_text()
    assert other.read_bytes() == before                 # already complete: not rewritten


def test_second_run_changes_nothing(good, capsys):
    old_bundle(good)
    migrate(good, now=AT)
    snap = snapshot(good)
    rep = migrate(good, now=AT + dt.timedelta(days=1))
    assert rep.already and not rep.changes and snapshot(good) == snap
    assert main(["migrate", "--bundle", str(good)]) == 0
    assert "already at ACF 2.0" in capsys.readouterr().out
    assert snapshot(good) == snap


def test_dry_run_writes_nothing_and_lists_changes(good, capsys):
    old_bundle(good)
    snap = snapshot(good)
    assert main(["migrate", "--bundle", str(good), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert snapshot(good) == snap
    assert "would migrate" in out and "E-001-first.md -> reference/epics/E-001-first.md" in out and "Responsibility -> Scope" in out and "tracker_refs" in out
    assert main(["migrate", "--bundle", str(good), "--dry-run", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["dry_run"] is True and data["from"] == "1.4" and data["changes"] and snapshot(good) == snap


def test_exit_codes(good, tmp_path, capsys):
    assert main(["migrate", "--bundle", str(tmp_path / "nope")]) == 2
    assert main(["migrate", "--bundle", str(good), "--history-dates", str(tmp_path / "missing.json")]) == 2
    old_bundle(good)
    bad = good / "work/features/F-003-c.md"
    put(good, "work/features/F-003-c.md", {"type": "feature", "id": "F-003", "title": "C", "status": "draft", "tier": "small", "description": "d", "epic": "E-404"}, FEAT)
    assert main(["migrate", "--bundle", str(good)]) == 1                     # an epic that does not exist: a person decides
    out = capsys.readouterr().out
    assert "need a person" in out and "F-003-c.md" in out and "epic: E-404" in bad.read_text()                # left in place
    assert main(["migrate", "--bundle", str(good)]) == 1                     # now at 2.0: nothing rewritten, but the leftover is listed again
    again = capsys.readouterr().out
    assert "still need a person" in again and "F-003-c.md" in again and "E-404" in again


def test_other_documents_naming_an_epic_id_are_listed(good):
    old_bundle(good)
    put(good, "work/features/F-004-d.md", {"type": "feature", "id": "F-004", "title": "D", "status": "draft", "tier": "small", "description": "d", "depends_on": ["E-002"]}, FEAT)
    rep = migrate(good, now=AT)
    assert [p for p, w in rep.left] == ["work/features/F-004-d.md"] and "depends_on" in rep.left[0][1]


def test_module_with_both_headings_is_left_for_a_person(good):
    old_bundle(good)
    (good / "modules/core.md").write_text((good / "modules/core.md").read_text() + "\n## Scope\n\nalready\n")
    rep = migrate(good, now=AT)
    assert any("both" in w for _p, w in rep.left) and "## Responsibility" in (good / "modules/core.md").read_text()


HIST = ["draft", "ready", "in-progress"]


def hist_bundle(good):
    old_bundle(good)
    put(good, "work/tasks/T-005-h.md", {"type": "task", "id": "T-005", "title": "H", "status": "in-progress", "feature": "F-001", "description": "d",
                                       "history": ["draft", "ready", {"status": "in-progress", "at": "2026-11-20T10:00:00Z", "by": "agent/x"}]}, OLD_TASK + "\n## Known\n\n## Unknown\n\n## Limitations\n")
    put(good, "work/tasks/T-006-h.md", {"type": "task", "id": "T-006", "title": "H", "status": "in-progress", "feature": "F-001", "description": "d",
                                       "history": HIST}, OLD_TASK + "\n## Known\n\n## Unknown\n\n## Limitations\n")
    p = good / "work/tasks/T-007-flow.md"
    p.write_text("---\ntype: task\nid: T-007\ntitle: f\nstatus: ready\nfeature: F-001\ndescription: d\nhistory: [draft, ready]\n---\n\n" + OLD_TASK + "\n## Known\n\n## Unknown\n\n## Limitations\n")
    return good


def entry(status, day):
    return {"status": status, "at": f"2026-11-{day:02d}T08:00:00Z", "by": "process:git-history", "note": f"dated from commit abc{day}"}


def test_history_dates_match_and_mismatch(good):
    hist_bundle(good)
    dates = {"work/tasks/T-001-open.md": [entry("draft", 1)],
             "work/tasks/T-005-h.md": [entry("draft", 2), entry("ready", 3), entry("in-progress", 4)],
             "work/tasks/T-006-h.md": [entry("draft", 5), entry("ready", 6), entry("in-progress", 7)],
             "work/tasks/T-007-flow.md": [entry("ready", 8)]}
    rep = migrate(good, history_dates=dates, now=AT)
    assert not rep.left and not rep.notes
    assert fm(good / "work/tasks/T-001-open.md")["history"] == [entry("draft", 1)]
    h5 = fm(good / "work/tasks/T-005-h.md")["history"]
    assert h5[0] == entry("draft", 2) and h5[1] == entry("ready", 3) and h5[2] == {"status": "in-progress", "at": "2026-11-20T10:00:00Z", "by": "agent/x"}     # a mapping is never overwritten
    assert fm(good / "work/tasks/T-006-h.md")["history"] == [entry("draft", 5), entry("ready", 6), entry("in-progress", 7)]
    assert fm(good / "work/tasks/T-007-flow.md")["history"] == ["draft", entry("ready", 8)]       # undated entries stay plain


def test_history_dates_mismatch_leaves_the_item_alone(good):
    hist_bundle(good)
    p = good / "work/tasks/T-006-h.md"
    before = p.read_bytes()
    dates = {"work/tasks/T-006-h.md": [entry("draft", 5), entry("in-review", 6)], "work/tasks/T-001-open.md": "junk"}
    rep = migrate(good, history_dates=dates, now=AT)
    assert p.read_bytes() == before and len(rep.notes) == 2 and not rep.left
    assert any("do not line up" in w for _p, w in rep.notes)


def test_migrate_runs_no_network_and_no_child_process(good, monkeypatch):
    old_bundle(good)

    def boom(*a, **k):
        raise AssertionError("the core reached for the outside world")
    monkeypatch.setattr(socket.socket, "connect", boom)
    monkeypatch.setattr(subprocess, "Popen", boom)
    assert main(["migrate", "--bundle", str(good)]) == 0


# ---- T-034: fixes from the T-032 review ------------------------------------------------------------------------
def test_version_forms():
    assert parse_version(2) == (2, 0) and parse_version(2.0) == (2, 0) and parse_version("2") == (2, 0) and parse_version("2.1") == (2, 1)
    for bad in ("1.4.0", "2.0.1", "v1.4", "abc", "", True, ["2.0"]):
        assert parse_version(bad) is None, bad
    assert below_2_0(1) and below_2_0("1.4") and not below_2_0(2) and not below_2_0("2.0")


def acf014(good, value):
    ix = good / "index.md"
    ix.write_text(re.sub(r"^acf_version:.*$", f"acf_version: {value}", ix.read_text(), flags=re.M))
    return [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF014"]


def test_acf014_judges_the_form_of_the_version(good):
    for ok in ('"2.0"', "2.0", "2", '"2"', '"2.3"', '"10.0"'):
        assert not acf014(good, ok), ok
    for bad in ('"1.4.0"', "1", "abc", '"v1.4"', '"2.0.1"'):
        hits = acf014(good, bad)
        assert len(hits) == 1 and hits[0].severity == "error", bad
    assert "MAJOR.MINOR" in acf014(good, '"1.4.0"')[0].message and "ackit migrate" in acf014(good, '"1.4"')[0].message


def test_migrate_keeps_crlf_line_endings(good):
    old_bundle(good)
    for rel in ("work/features/F-001-a.md", "modules/core.md", "work/epics/E-001-first.md", "index.md"):
        p = good / rel
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    lf = (good / "work/tasks/T-001-open.md").read_bytes()
    migrate(good, now=AT)
    for rel in ("work/features/F-001-a.md", "modules/core.md", "reference/epics/E-001-first.md", "index.md"):
        raw = (good / rel).read_bytes()
        assert b"\r\n" in raw and raw.count(b"\r\n") == raw.count(b"\n"), rel
    assert b"\r" not in (good / "work/tasks/T-001-open.md").read_bytes() and lf != (good / "work/tasks/T-001-open.md").read_bytes()    # an LF file stays LF
    assert fm(good / "work/features/F-001-a.md")["tracker_refs"] == [{"kind": "epic", "key": "PROJ-7"}]


def test_migrate_keeps_a_comment_on_the_epic_line(good):
    old_bundle(good)
    p = good / "work/features/F-001-a.md"
    p.write_text(p.read_text().replace("epic: E-001", "epic: E-001   # the first one"))
    migrate(good, now=AT)
    text = p.read_text()
    assert "tracker_refs:  # the first one\n" in text and "\nepic:" not in text and "the first one" in text
    assert fm(p)["tracker_refs"] == [{"kind": "epic", "key": "PROJ-7"}]


def test_epic_type_guide_comment_is_dropped_from_the_converted_document(good):
    old_bundle(good)
    guide = "<!-- ACF epic: A body of work delivered by several features.\n  writes: x\n  closed when all features are done\n-->\n\n"
    p = good / "work/epics/E-002-second.md"
    p.write_text(p.read_text().replace("\n## Goal", "\n" + guide + "## Goal", 1))
    keep = good / "work/epics/E-001-first.md"
    keep.write_text(keep.read_text().replace("## Goal", "<!-- my own note -->\n\n## Goal", 1))
    migrate(good, now=AT)
    out = (good / "reference/epics/E-002-second.md").read_text()
    assert "ACF epic" not in out and "closed when all features" not in out and out.count("## Goal") == 1 and "---\n\n## Goal" in out
    assert "<!-- my own note -->" in (good / "reference/epics/E-001-first.md").read_text()       # only the kit's own guide goes


def test_epic_description_joins_a_hard_wrapped_first_paragraph(good):
    old_bundle(good)
    put(good, "work/epics/E-003-third.md", {"type": "epic", "id": "E-003", "title": "Third", "status": "draft"},
        "## Goal\n\nFirst line of the goal, wrapped\nonto a second line and a third,\nending here.\n\nA second paragraph.\n\n- item\n")
    migrate(good, now=AT)
    assert fm(good / "reference/epics/E-003-third.md")["description"] == "First line of the goal, wrapped onto a second line and a third, ending here."
    assert fm(good / "reference/epics/E-001-first.md")["description"] == "Deliver the first thing."


def test_leftovers_survive_the_first_run(good, capsys):
    old_bundle(good)
    put(good, "work/features/F-003-c.md", {"type": "feature", "id": "F-003", "title": "C", "status": "draft", "tier": "small", "description": "d", "epic": "E-404"}, FEAT)
    put(good, "work/features/F-004-d.md", {"type": "feature", "id": "F-004", "title": "D", "status": "draft", "tier": "small", "description": "d", "depends_on": ["E-002"]}, FEAT)
    assert main(["migrate", "--bundle", str(good)]) == 1
    capsys.readouterr()
    snap = snapshot(good)
    rep = migrate(good, now=AT + dt.timedelta(days=1))
    assert rep.already and not rep.changes and snapshot(good) == snap
    assert sorted(p for p, _w in rep.left) == ["work/features/F-003-c.md", "work/features/F-004-d.md"]
    assert main(["migrate", "--bundle", str(good)]) == 1
    out = capsys.readouterr().out
    assert "already at ACF 2.0" in out and "still need a person" in out and "F-003-c.md" in out and "F-004-d.md" in out
    assert main(["migrate", "--bundle", str(good), "--json"]) == 1
    assert len(json.loads(capsys.readouterr().out)["left"]) == 2
    (good / "work/features/F-003-c.md").write_text((good / "work/features/F-003-c.md").read_text().replace("epic: E-404\n", ""))
    (good / "work/features/F-004-d.md").write_text((good / "work/features/F-004-d.md").read_text().replace("depends_on:\n- E-002\n", ""))
    assert main(["migrate", "--bundle", str(good)]) == 0                    # done by hand: clean


def test_a_clean_2_0_bundle_has_no_leftovers(good):
    rep = migrate(good, now=AT)
    assert rep.already and not rep.left


def test_a_file_with_mixed_line_endings_is_still_migrated(good):
    old_bundle(good)
    p = good / "modules/core.md"
    raw = p.read_bytes()
    p.write_bytes(raw.replace(b"\n", b"\r\n", 3))                      # the first three lines CRLF, the rest LF: mixed
    other = good / "work/tasks/T-002-closed.md"                          # closed: the migration does not touch it
    other.write_bytes(other.read_bytes().replace(b"\n", b"\r\n", 2))
    before = other.read_bytes()
    rep = migrate(good, now=AT)
    mod = p.read_text()
    assert "## Scope" in mod and "## Known" in mod and any(path == "modules/core.md" for path, _w in rep.changes)       # the edit was made, not silently skipped
    assert b"\r" not in p.read_bytes()                                  # a mixed file that is edited comes out as LF
    assert other.read_bytes() == before                                 # a mixed file the migration does not change stays byte for byte


def test_a_malformed_2_x_version_is_not_migrated_again(good, capsys):
    """`2.0.1` fails ACF014 but is already 2.0 or later: migrate must not rewrite the root index (that would reset `migrated.at`)."""
    ix = good / "index.md"
    ix.write_text(re.sub(r"^acf_version:.*$", 'acf_version: "2.0.1"', ix.read_text(), flags=re.M) + "")
    before = snapshot(good)
    rep = migrate(good, now=AT)
    assert rep.already and not rep.changes and snapshot(good) == before and "set it to" in rep.left[0][1]
    assert main(["migrate", "--bundle", str(good)]) == 1
    assert "still need a person" in capsys.readouterr().out
    assert snapshot(good) == before


def test_a_malformed_1_x_version_is_migrated(good):
    old_bundle(good)
    ix = good / "index.md"
    ix.write_text(re.sub(r"^acf_version:.*$", 'acf_version: "1.4.0"', ix.read_text(), flags=re.M))
    rep = migrate(good, now=AT)
    assert not rep.already and fm(ix)["acf_version"] == "2.0" and fm(ix)["migrated"]["from"] == "1.4.0"


LONG = " ".join(["word"] * 80)


@pytest.mark.parametrize("goal, want", [
    ("**Bold** start line\ncontinues here\n\nsecond", "**Bold** start line continues here"),
    ("*emph* only line", "*emph* only line"),
    ("- a\n- b\n\nthen prose", "then prose"),
    ("* a\n* b", "T"),
    ("+ a", "T"),
    ("```\ncode line\n```\n\nReal prose\nhere.", "Real prose here."),
    ("```\ncode only", "T"),
    ("~~~\nx\n~~~\nAfter fence", "After fence"),
    ("<!-- one -->\nProse", "Prose"),
    ("<!-- multi\nline\nguide -->\nProse after", "Prose after"),
    ("<!-- never closed\nProse", "T"),
    ("Prose first\n1. one\n2. two", "Prose first"),
    ("Prose first\n1) one", "Prose first"),
    ("1. one\n2. two\n\nlater prose", "later prose"),
    ("Line one\r\ncontinued\r\n\r\nnext", "Line one continued"),
    ("", "T"),
    ("   \n\n", "T"),
])
def test_description_from_cases(goal, want):
    from ackit.migrate import description_from
    class D:
        body = f"## Goal\n\n{goal}\n"
        title = "T"
    assert description_from(D) == want


def test_description_from_is_capped_on_a_word_boundary():
    from ackit.migrate import DESCRIPTION_MAX, description_from

    class D:
        body = f"## Goal\n\n{LONG}\n"
        title = "T"
    got = description_from(D)
    assert len(got) <= DESCRIPTION_MAX and got.endswith("…") and got[:-1].split() == ["word"] * len(got[:-1].split())


def test_description_from_falls_back_to_scope_then_title():
    from ackit.migrate import description_from

    class D:
        body = "## Goal\n\n- only a list\n\n## Scope\n\nScope prose\n"
        title = "T"
    assert description_from(D) == "Scope prose"
