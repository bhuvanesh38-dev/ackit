"""I-004: a status move records {status, at, by}; earlier entries are kept as written."""
import datetime as dt

from ackit.bundle import Bundle, split_frontmatter
from ackit.cli import main
from ackit.scaffold import set_status, verify_doc
from ackit.validate import validate
from conftest import NOW, feature, put

GOAL = "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n"
AT = dt.datetime(2026, 11, 27, 10, 0, tzinfo=dt.timezone.utc)


def task(root, **over):
    feature(root)
    meta = {"type": "task", "id": "T-001", "title": "t", "status": "draft", "feature": "F-001", "description": "d"}
    meta.update(over)
    return put(root, "work/tasks/T-001-t.md", meta, GOAL)


def hist(p):
    return split_frontmatter(p.read_text())[0]["history"]


def test_move_records_date_and_actor(good):
    p = task(good)
    set_status(Bundle.load(good), "T-001", "ready", by="human:ann", now=AT)
    assert hist(p) == ["draft", {"status": "ready", "at": "2026-11-27T10:00:00Z", "by": "human:ann"}]


def test_move_without_actor_leaves_by_out(good, monkeypatch):
    monkeypatch.delenv("ACKIT_AUTHOR", raising=False)
    p = task(good)
    assert main(["status", "--bundle", str(good), "T-001", "ready"]) == 0
    last = hist(p)[-1]
    assert last["status"] == "ready" and "by" not in last and dt.datetime.fromisoformat(last["at"].replace("Z", "+00:00"))


def test_actor_from_flag_then_environment(good, monkeypatch):
    p = task(good)
    monkeypatch.setenv("ACKIT_AUTHOR", "env-user")
    assert main(["status", "--bundle", str(good), "T-001", "ready"]) == 0
    assert hist(p)[-1]["by"] == "env-user"
    assert main(["status", "--bundle", str(good), "T-001", "in-progress", "--by", "flag-user"]) == 0
    assert hist(p)[-1]["by"] == "flag-user"


def test_earlier_entries_kept_as_written(good):
    old = {"status": "ready", "at": "2026-01-01T00:00:00Z", "by": "x", "note": "kept"}
    p = task(good, status="ready", history=["draft", old])
    set_status(Bundle.load(good), "T-001", "in-progress", by="y", now=AT)
    h = hist(p)
    assert h[0] == "draft" and h[1] == old and h[2]["status"] == "in-progress"


def test_move_after_a_mapping_entry_checks_its_status(good, capsys):
    p = task(good, status="ready", history=["draft", {"status": "in-progress", "at": "2026-01-01T00:00:00Z"}])
    before = p.read_text()
    assert main(["status", "--bundle", str(good), "T-001", "in-progress"]) == 1     # history says in-progress, status ready
    assert "fix it by hand first" in capsys.readouterr().err and p.read_text() == before


def test_written_history_validates(good):
    p = task(good)
    for s in ["ready", "in-progress", "in-review"]:
        set_status(Bundle.load(good), "T-001", s, by="human:ann", now=AT)
    assert not [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF007" and "T-001" in i.path]
    assert [h if isinstance(h, str) else h["status"] for h in hist(p)] == ["draft", "ready", "in-progress", "in-review"]


def test_verify_status_records_the_move_once(good):
    p = put(good, "decisions/ADR-0099-x.md", {"type": "decision", "id": "ADR-0099", "title": "x", "status": "proposed", "history": ["proposed"]})
    verify_doc(p, "human:owner", "accepted", now=AT)
    verify_doc(p, "human:owner", "accepted", now=AT)        # re-attesting adds a signature, not a second entry
    h = hist(p)
    assert h == ["proposed", {"status": "accepted", "at": "2026-11-27T10:00:00Z", "by": "human:owner"}]
