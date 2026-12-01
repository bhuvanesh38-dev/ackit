"""F-006 / T-024: `ackit status --note` writes `note` on the new history entry; it is left out when not given."""
from ackit.bundle import Bundle
from ackit.cli import main
from ackit.scaffold import history_entry, set_status
from ackit.validate import validate
from conftest import NOW
from test_i004_status_history import AT, hist, task


def test_note_is_written_on_the_new_entry(good):
    p = task(good)
    assert main(["status", "--bundle", str(good), "T-001", "ready", "--by", "agent/x", "--note", "criteria agreed"]) == 0
    last = hist(p)[-1]
    assert last["status"] == "ready" and last["by"] == "agent/x" and last["note"] == "criteria agreed"
    assert hist(p)[0] == "draft"                                    # the earlier entry is untouched


def test_note_is_left_out_when_not_given_or_blank(good):
    p = task(good)
    assert main(["status", "--bundle", str(good), "T-001", "ready"]) == 0
    assert "note" not in hist(p)[-1]
    assert main(["status", "--bundle", str(good), "T-001", "in-progress", "--note", "   "]) == 0
    assert "note" not in hist(p)[-1]


def test_note_does_not_change_the_other_entries_or_validity(good):
    p = task(good)
    set_status(Bundle.load(good), "T-001", "ready", by="a", now=AT, note="first")
    set_status(Bundle.load(good), "T-001", "in-progress", by="b", now=AT)
    h = hist(p)
    assert h[1]["note"] == "first" and "note" not in h[2]
    assert not [i for i in validate(Bundle.load(good), now=NOW) if i.code == "ACF007" and "T-001" in i.path]


def test_history_entry_shape():
    assert history_entry("ready", AT, None) == {"status": "ready", "at": "2026-11-27T10:00:00Z"}
    assert history_entry("ready", AT, "x", "why") == {"status": "ready", "at": "2026-11-27T10:00:00Z", "by": "x", "note": "why"}
