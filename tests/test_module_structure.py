"""F-007 / T-045: a module reads as a brief intro plus parts that each own one responsibility (ADR-0036): the kit defines what each
part owns once; a part states its boundary (ACF056); a folder module with parts maps them (ACF057); `ackit new module-part`
keeps the map; the templates, `ackit types`, `module show` and SPEC print the one definition."""
import json
import re
from pathlib import Path

import pytest

from ackit import parts as parts_mod
from ackit.bundle import Bundle, load_registry
from ackit.cli import main
from ackit.validate import validate
from conftest import NOW, put

ROOT = Path(__file__).parent.parent
MOD = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nl\n\n## Owners\n\no\n"
KU = "\n## Known\n\nnone\n\n## Unknown\n\nnone\n"


def codes(root, *only):
    main(["index", "--bundle", str(root), "--write"])
    return [(i.code, i.message) for i in validate(Bundle.load(root), now=NOW) if not only or i.code in only]


def module(root, body=MOD):
    return put(root, "modules/m1/module.md", {"type": "module", "id": "M-m1", "title": "m", "path": "src/m"}, body)


def part(root, name="data", boundary="## Boundary\n\n- Covers: tables\n- Not here: runtime steps -> `flows`\n", parts_map=True):
    return put(root, f"modules/m1/{name}.md", {"type": "module-part", "title": name, "module": "M-m1", "part": name},
               f"# {name}\n\n{boundary}{KU}", parts_map=parts_map)


# ---------------------------------------------------------------- ACF056: a part states its boundary

def test_good_boundary_is_clean(good):
    module(good)
    part(good)
    assert codes(good) == []


@pytest.mark.parametrize("boundary, fragment", [
    ("## Boundary\n\n- Not here: steps -> `flows`\n", "Covers"),
    ("## Boundary\n\n- Covers: tables\n", "Not here"),
    ("## Boundary\n\n- Covers: tables\n- Not here: steps live elsewhere\n", "names no other part"),
    ("## Boundary\n\n- Covers: tables\n- Not here: more tables -> `data`\n", "names no other part"),   # its own part does not count
])
def test_bad_boundary_fails_acf056(good, boundary, fragment):
    module(good)
    part(good, boundary=boundary)
    msgs = [m for c, m in codes(good, "ACF056")]
    assert msgs and any(fragment in m for m in msgs), msgs


def test_missing_boundary_is_acf005(good):
    module(good)
    put(good, "modules/m1/data.md", {"type": "module-part", "title": "d", "module": "M-m1", "part": "data"}, "# d\n\n## Boundary\n\n- Covers: t\n- Not here: x -> `flows`\n" + KU)
    path = good / "modules/m1/data.md"
    path.write_text(path.read_text().replace("## Boundary", "## Bounds"))
    assert [m for c, m in codes(good, "ACF005")] == ["missing required section 'Boundary'"]


def test_a_link_to_the_same_part_of_another_module_counts(good):
    module(good)
    part(good, "changes", boundary="## Boundary\n\n- Covers: this module's changes\n- Not here: changes of the whole engine -> [parent changes](../base/changes.md)\n")
    assert codes(good, "ACF056") == []


def test_a_link_to_another_part_names_it(good):
    module(good)
    part(good, boundary="## Boundary\n\n- Covers: tables\n- Not here: steps, see [flows](flows.md)\n")
    assert codes(good, "ACF056") == []


# ---------------------------------------------------------------- ACF057: a folder module maps its parts

def test_folder_module_with_parts_and_no_map_fails(good):
    module(good)
    part(good, parts_map=False)
    assert any("needs `## Parts`" in m for c, m in codes(good, "ACF057"))


def test_folder_module_without_parts_needs_no_map(good):
    module(good)
    assert codes(good, "ACF057") == []


def test_map_must_list_every_part_and_no_other(good):
    module(good, MOD.replace("## Known", "## Parts\n\n- [data](data.md): tables\n- [flows](flows.md): steps\n\n## Known", 1))
    part(good, "data", parts_map=False)
    part(good, "interfaces", parts_map=False)
    msgs = [m for c, m in codes(good, "ACF057")]
    assert any("lists `flows`, but there is no `flows.md`" in m for m in msgs)
    assert any("`interfaces.md` is not in `## Parts`" in m for m in msgs)


@pytest.mark.parametrize("entry, fragment", [
    ("- data: tables", "is not `- [<part>](<part>.md)"),
    ("- [data](data.md):", "does not say what the part owns"),
    ("- [data](data.md): tables\n- [data](data.md): again", "twice"),
])
def test_bad_map_entries(good, entry, fragment):
    module(good, MOD.replace("## Known", f"## Parts\n\n{entry}\n\n## Known", 1))
    part(good, parts_map=False)
    assert any(fragment in m for c, m in codes(good, "ACF057"))


# ---------------------------------------------------------------- the kit keeps the map and prints the one definition

def test_new_module_part_adds_its_map_line_and_validates(good):
    assert main(["new", "module", "Pay", "--bundle", str(good), "--folder", "--set", "path=src/pay"]) == 0
    for n in ("flows", "data"):
        assert main(["new", "module-part", f"Pay {n}", "--bundle", str(good), "--set", "module=M-pay", "--set", f"part={n}"]) == 0
    reg = load_registry()
    text = (good / "modules/pay/module.md").read_text()
    assert parts_mod.map_line(reg, "flows") in text and parts_mod.map_line(reg, "data") in text
    assert text.index("## Parts") < text.index("## Known")
    flows = (good / "modules/pay/flows.md").read_text()
    assert f"- Covers: {parts_mod.owns(reg, 'flows')}" in flows and "-> `data`" in flows
    assert codes(good, "ACF056", "ACF057") == []


def test_one_file_module_template_has_no_parts_map(good):
    assert main(["new", "module", "Small", "--bundle", str(good), "--set", "path=src/s"]) == 0
    assert not re.search(r"^## Parts$", (good / "modules/small.md").read_text(), re.M)


def test_each_part_is_defined_once_and_every_place_prints_that_definition():
    reg = load_registry()
    spec = reg["types"]["module-part"]
    assert list(spec["parts"]) == spec["enums"]["part"]                       # every part has its one definition
    for f in (ROOT / "src/ackit/data/templates").glob("module-part-*.md.j2"):
        t = f.read_text()
        assert "{{ owns }}" in t and "{% for p, o in others %}" in t, f.name          # rendered from the definition, not written by hand
        assert "## Boundary" in t and "## Known" in t and "## Unknown" in t, f.name
        assert "remove the section" not in t, f.name                                  # Unknown is required (ADR-0034)
    spec_md = (ROOT / "SPEC.md").read_text()
    doc_types = (ROOT / "docs/DOC-TYPES.md").read_text()
    for name, text in spec["parts"].items():
        assert f"| `{name}` | {text} |" in spec_md, name                             # SPEC section 5 table
        assert f"  - `{name}`: {text}" in doc_types, name                            # generated reference


def test_module_show_prints_what_each_part_owns(good, capsys):
    module(good)
    part(good, "flows", boundary="## Boundary\n\n- Covers: steps\n- Not here: tables -> `data`\n")
    main(["index", "--bundle", str(good), "--write"])
    capsys.readouterr()
    assert main(["module", "show", "M-m1", "--bundle", str(good), "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)["parts"]
    assert rows == [{"module": "M-m1", "part": "flows", "path": "modules/m1/flows.md", "owns": parts_mod.owns(load_registry(), "flows")}]


def test_add_to_map_keeps_the_rest_of_the_body():
    body = "\n# m\n\n## Scope\n\ns\n\n## Parts\n\n- [a](a.md): x\n\n## Known\n\nnone\n"
    out = parts_mod.add_to_map(body, "- [b](b.md): y")
    assert "- [a](a.md): x\n- [b](b.md): y\n\n## Known" in out
    out2 = parts_mod.add_to_map("\n# m\n\n## Scope\n\ns\n\n## Known\n\nnone\n", "- [b](b.md): y")
    assert re.search(r"## Parts\n\n- \[b\]\(b\.md\): y\n\n## Known", out2)


def test_add_to_map_keeps_crlf_and_a_blank_line_before_a_new_section():
    out = parts_mod.add_to_map("\r\n# m\r\n\r\n## Scope\r\n\r\ns\r\n", "- [b](b.md): y")
    assert "\n" not in out.replace("\r\n", "") and "s\r\n\r\n## Parts\r\n\r\n- [b](b.md): y" in out


def test_a_reworded_map_entry_is_not_added_twice(good):
    assert main(["new", "module", "Pay", "--bundle", str(good), "--folder", "--set", "path=src/pay"]) == 0
    assert main(["new", "module-part", "Pay flows", "--bundle", str(good), "--set", "module=M-pay", "--set", "part=flows"]) == 0
    mod = good / "modules/pay/module.md"
    mod.write_text(mod.read_text().replace(parts_mod.map_line(load_registry(), "flows"), "- [flows](flows.md) - paying an order"))
    (good / "modules/pay/flows.md").unlink()
    assert main(["new", "module-part", "Pay flows", "--bundle", str(good), "--set", "module=M-pay", "--set", "part=flows"]) == 0
    assert mod.read_text().count("](flows.md)") == 1
