"""F-007 / T-035: a module part states its own facts (ADR-0034): `## Known` and `## Unknown` both required, ACF050 to ACF052,
the `module show` rollup, the start gate, the templates and the text."""
import json
from pathlib import Path

import pytest

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.gates import check_gate
from ackit.validate import validate
from conftest import NOW, put

MODULE_BODY = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n\n## Owners\n\no\n"
GOOD_KNOWN = "- the table is `src/m1/db.sql:3` @ 2026-11-20"
ROOT = Path(__file__).parent.parent


def module(root, slug="m1", parent=None, unknown="none", lim="none known"):
    meta = {"type": "module", "id": f"M-{slug}", "title": slug, "path": f"src/{slug}"}
    if parent:
        meta["parent"] = parent
    body = MODULE_BODY.replace("## Unknown\n\nnone", f"## Unknown\n\n{unknown}").replace("none known", lim)
    return put(root, f"modules/{slug}/module.md", meta, body)


def part(root, name="data", slug="m1", known=GOOD_KNOWN, unknown="none", body=None, **meta):
    if body is None:
        body = "# p\n"
        if known is not None:
            body += f"\n## Known\n\n{known}\n"
        if unknown is not None:
            body += f"\n## Unknown\n\n{unknown}\n"
    return put(root, f"modules/{slug}/{name}.md", {"type": "module-part", "title": name, "module": f"M-{slug}", "part": name, **meta}, body)


def codes(root, *only):
    main(["index", "--bundle", str(root), "--write"])
    return [(i.code, i.message) for i in validate(Bundle.load(root), now=NOW) if not only or i.code in only]


def test_part_with_known_and_unknown_is_clean(good):
    module(good)
    part(good)
    assert codes(good) == []


def test_part_without_unknown_fails_acf005(good):
    module(good)
    part(good, unknown=None)
    assert [m for c, m in codes(good, "ACF005")] == ["missing required section 'Unknown'"]


def test_misspelt_unknown_heading_fails_acf005(good):
    module(good)
    part(good, body="# p\n\n## Known\n\nnone\n\n## Unkown\n\n- q, find: ask, blocking: yes\n")
    assert [c for c, _ in codes(good, "ACF005")] == ["ACF005"]


def test_lone_none_is_allowed_in_unknown(good):
    module(good)
    part(good, unknown="none")
    assert codes(good) == []


def test_module_as_a_path_is_an_acf016_error(good):
    module(good)
    part(good, module="modules/m1/module.md")
    got = codes(good, "ACF016")
    assert len(got) == 1 and "must be the module's id (M-m1)" in got[0][1]


def test_module_as_an_unknown_id_is_still_an_error(good):
    module(good)
    part(good, module="M-nosuch")
    assert codes(good, "ACF018")


def test_optional_sections_key_is_gone():
    assert "optional_sections" not in (ROOT / "src/ackit/data/types.yaml").read_text()


def test_part_without_known_fails_acf005(good):
    module(good)
    part(good, known=None)
    assert [c for c, m in codes(good, "ACF005")] == ["ACF005"]


def test_empty_known_past_draft_is_an_error_like_a_module(good):
    module(good)
    part(good, known="", status="stable")
    assert [c for c, _ in codes(good, "ACF025")] == ["ACF025"]


def test_lone_none_is_allowed(good):
    module(good)
    part(good, known="none", unknown="none")
    assert codes(good) == []


def test_unsourced_known_bullet_fails_acf050(good):
    module(good)
    part(good, known="- the table has three columns @ 2026-11-20")
    assert [c for c, m in codes(good, "ACF050") if "no source" in m]


def test_known_bullet_without_at_marker_fails_acf050(good):
    module(good)
    part(good, known="- the table is `src/m1/db.sql:3`")
    got = codes(good, "ACF050")
    assert len(got) == 1 and "needs `@" in got[0][1] and "module-part" in got[0][1]


@pytest.mark.parametrize("marker", ["@ 2026-11-20", "@ abc1234", "@abc1234def"])
def test_at_marker_forms_pass(good, marker):
    module(good)
    part(good, known=f"- the table is `src/m1/db.sql:3` {marker}")
    assert codes(good, "ACF050") == []


def test_bad_calendar_date_after_at_fails(good):
    module(good)
    part(good, known="- the table is `src/m1/db.sql:3` @ 2026-13-45")
    assert codes(good, "ACF050")


def test_hedge_word_fails_acf051(good):
    module(good)
    part(good, known="- the table is probably `src/m1/db.sql:3` @ 2026-11-20")
    assert [c for c, _ in codes(good, "ACF051")] == ["ACF051"]


@pytest.mark.parametrize("bad", ["- who owns it", "- who owns it, find: ask", "- who owns it, blocking: no"])
def test_bad_unknown_bullet_fails_acf052(good, bad):
    module(good)
    part(good, unknown=bad)
    assert [c for c, _ in codes(good, "ACF052")] == ["ACF052"]


def test_unknown_prose_fails_acf052(good):
    module(good)
    part(good, unknown="Not sure who owns it.")
    assert [c for c, _ in codes(good, "ACF052")] == ["ACF052"]


def test_good_unknown_bullet_passes(good):
    module(good)
    part(good, unknown="- who owns it, find: ask the lead, blocking: yes")
    assert codes(good) == []


def test_changes_part_carries_known_beside_entries(good):
    module(good)
    entry = "## 2026-11-20 - fix: a fix\n\n**Version:** 1\n**Environments:** dev\n**Task:** T-001\n**Docs updated:** flows\n"
    part(good, "changes", body=f"# c\n\n{entry}\n## Known\n\n{GOOD_KNOWN}\n\n## Unknown\n\nnone\n")
    assert codes(good) == []
    part(good, "changes", body=f"# c\n\n{entry}")
    assert [m for _, m in codes(good, "ACF005")] == ["missing required section 'Known'", "missing required section 'Unknown'"]


def test_one_file_module_sections_are_not_changed(good):
    put(good, "modules/solo.md", {"type": "module", "id": "M-solo", "title": "s", "path": "x"}, MODULE_BODY)
    assert codes(good) == []


# ---------------------------------------------------------------- module show
@pytest.fixture
def tree(good):
    module(good, "m1", unknown="- mod q, find: ask, blocking: no")
    module(good, "sub", parent="M-m1")
    part(good, "data", "m1", unknown="- own not blocking, find: ask, blocking: no\n- own blocking, find: ask, blocking: yes")
    part(good, "flows", "sub", unknown="- sub-part blocking, find: ask, blocking: yes")
    return good


def show(root, *args):
    return json.loads(_run(root, ["--json", *args]))


def _run(root, args, capsys=None):
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert main(["module", "show", "M-m1", "--bundle", str(root), *args]) == 0
    return buf.getvalue()


def test_rollup_lists_parts_blocking_first_and_names_the_document(tree):
    v = show(tree)
    un = v["open_unknowns"]
    assert [u["blocking"] for u in un] == [True, False, False]
    assert un[0]["text"].startswith("own blocking") and un[0]["document"] == "modules/m1/data.md" and un[0]["part"] == "data"
    assert {u["document"] for u in un} == {"modules/m1/data.md", "modules/m1/module.md"}
    assert all(u["module"] == "M-m1" for u in un)                         # the sub-module is not in scope without --with-sub


def test_rollup_with_sub_includes_sub_module_parts(tree):
    un = show(tree, "--with-sub")["open_unknowns"]
    assert len(un) == 4 and [u["blocking"] for u in un] == [True, True, False, False]
    sub = next(u for u in un if u["document"] == "modules/sub/flows.md")
    assert sub["module"] == "M-sub" and sub["part"] == "flows"


def test_rollup_text_names_the_document(tree):
    out = _run(tree, ["--with-sub"])
    lines = out.split("open unknowns:")[1].splitlines()[1:5]
    assert lines[0].startswith("  M-m1  [blocking]") and lines[0].endswith("(modules/m1/data.md)")
    assert lines[1].startswith("  M-sub  [blocking]") and lines[1].endswith("(modules/sub/flows.md)")
    assert all(ln.endswith(")") for ln in lines)


def test_json_keeps_the_old_keys(tree):
    u = show(tree)["open_unknowns"][0]
    assert {"module", "text", "blocking"} <= set(u)


def test_module_limitations_still_roll_up_with_document(good):
    module(good, "m1", lim="cannot do X")
    module(good, "sub", parent="M-m1", lim="cannot do Y")
    lim = show(good, "--with-sub")["limitations"]
    assert [(x["module"], x["document"]) for x in lim] == [("M-m1", "modules/m1/module.md"), ("M-sub", "modules/sub/module.md")]
    assert "(modules/sub/module.md)" in _run(good, ["--with-sub"])


# ---------------------------------------------------------------- start gate
def task(root, mods):
    put(root, "work/tasks/T-001-x.md", {"type": "task", "id": "T-001", "title": "x", "status": "ready", "history": ["draft", "ready"], "modules": mods},
        "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\n- fact `src/a.py:3`\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n")


def gate(root):
    return {c.name: c for c in check_gate(Bundle.load(root), "start", "T-001", now=NOW).checks}["blocking-unknowns"]


def test_start_gate_stops_on_a_blocking_unknown_in_a_part(good):
    module(good)
    part(good, unknown="- q, find: ask, blocking: yes")
    task(good, ["M-m1"])
    c = gate(good)
    assert c.level == "fail" and "modules/m1/data.md" in c.detail


def test_start_gate_passes_on_a_non_blocking_part_unknown(good):
    module(good)
    part(good, unknown="- q, find: ask, blocking: no")
    task(good, ["M-m1"])
    assert gate(good).level == "pass"


def test_start_gate_ignores_parts_of_a_module_the_task_does_not_name(good):
    module(good)
    module(good, "other")
    part(good, slug="other", unknown="- q, find: ask, blocking: yes")
    task(good, ["M-m1"])
    assert gate(good).level == "pass"


def test_start_gate_reads_parts_of_sub_modules(good):
    module(good, "m1")
    module(good, "sub", parent="M-m1")
    part(good, "flows", "sub", unknown="- q, find: ask, blocking: yes")
    task(good, ["M-m1"])
    assert gate(good).level == "fail"


def test_gate_and_module_show_agree_on_a_part_naming_its_module_by_path(good):
    """A path form is refused by validation (ACF016), so the gate and `module show` never see a part they would skip."""
    module(good)
    part(good, unknown="- q, find: ask, blocking: yes", module="modules/m1/module.md")
    assert codes(good, "ACF016")


# ---------------------------------------------------------------- templates and text
PARTS = ["architecture", "flows", "interfaces", "data", "dependencies", "environments", "rules-and-traps", "changes"]


def test_every_part_template_has_known_and_unknown():
    for f in (ROOT / "src/ackit/data/templates").glob("module-part-*.md.j2"):
        t = f.read_text()
        assert "## Known" in t and "## Unknown" in t, f.name


def test_new_parts_validate_strict(good):
    module(good)
    for n in PARTS:
        assert main(["new", "module-part", n, "--bundle", str(good), "--set", "module=M-m1", "--set", f"part={n}", "--slug", n]) == 0
        p = good / "modules/m1" / f"{n}.md"
        assert p.exists() or (good / "modules" / f"{n}.md").exists()


def test_module_template_says_it_keeps_cross_cutting_facts():
    assert "Cross-cutting" in (ROOT / "src/ackit/data/templates/module.md.j2").read_text()


def test_spec_and_adr_describe_the_change():
    spec = (ROOT / "SPEC.md").read_text()
    assert "ADR-0034" in spec and "module part" in spec
    adr = next((ROOT / "docs/decisions").glob("ADR-0034-*.md")).read_text()
    assert "status: accepted" in adr and "ADR-0025" in adr and "ADR-0028" in adr
