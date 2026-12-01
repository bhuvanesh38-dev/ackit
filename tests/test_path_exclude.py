"""F-007 / T-036: a module's optional `path_exclude` (ADR-0035): the ACF029 shape check, `module show`, the template text."""
import json

import pytest

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.validate import validate
from conftest import NOW, put

BODY = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nl\n\n## Owners\n\no\n"


def module(root, **over):
    meta = {"type": "module", "id": "M-m1", "title": "m1", "path": "src/m1"}
    meta.update(over)
    return put(root, "modules/m1.md", meta, BODY)


def acf029(root):
    main(["index", "--bundle", str(root), "--write"])
    return [i for i in validate(Bundle.load(root), now=NOW) if i.code in ("ACF029", "ACF004")]


@pytest.mark.parametrize("good_value", [["src/m1/gen/**"], ["a", "b/*.java", "**/*.tmp"], ["a..b", "dir/.hidden"]])
def test_valid_path_exclude_passes(good, good_value):
    module(good, path_exclude=good_value)
    assert acf029(good) == []


@pytest.mark.parametrize("bad", ["src/gen", "", [], [""], ["a", " "], ["a", 3], ["/abs/path"], ["../up"], ["a/../b"], ["a/.."], {"a": 1}, 5, None,
                                 # review REV-T-036-039 finding 1: Windows forms, home, padding, control characters, duplicates
                                 ["..\\x"], ["a\\..\\b"], ["C:\\x"], ["C:/x"], ["\\\\srv\\share"], [" /abs"], [" .."], ["a "],
                                 ["~/x"], ["a\n"], ["a\tb"], ["a", "a"]])
def test_bad_path_exclude_fails_acf029(good, bad):
    module(good, path_exclude=bad)
    assert [i for i in acf029(good) if i.code == "ACF029" and "path_exclude" in i.message]


def test_absent_path_exclude_is_fine(good):
    module(good)
    assert acf029(good) == []


def test_module_show_prints_path_exclude(good, capsys):
    module(good, path_exclude=["src/m1/gen/**", "src/m1/*.tmp"])
    main(["index", "--bundle", str(good), "--write"])
    capsys.readouterr()
    assert main(["module", "show", "M-m1", "--bundle", str(good)]) == 0
    assert "path_exclude: src/m1/gen/**, src/m1/*.tmp" in capsys.readouterr().out
    assert main(["module", "show", "M-m1", "--bundle", str(good), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["path_exclude"] == ["src/m1/gen/**", "src/m1/*.tmp"]


def test_module_show_without_path_exclude_prints_no_line(good, capsys):
    module(good)
    main(["index", "--bundle", str(good), "--write"])
    capsys.readouterr()
    main(["module", "show", "M-m1", "--bundle", str(good), "--json"])
    assert json.loads(capsys.readouterr().out)["path_exclude"] is None
    main(["module", "show", "M-m1", "--bundle", str(good)])
    assert "path_exclude" not in capsys.readouterr().out


def test_template_and_spec_describe_path_exclude(tmp_path):
    from pathlib import Path
    from ackit.scaffold import new_doc
    p = new_doc(tmp_path, "module", "Payments", ident="M-payments", extras={"path": "src/pay"}, guide=False)
    assert "path_exclude" in p.read_text()
    spec = (Path(__file__).parent.parent / "SPEC.md").read_text()
    assert "`path_exclude`" in spec and "ADR-0035" in spec


def test_new_module_with_path_exclude_validates_strict(good):
    assert main(["new", "module", "Payments", "--bundle", str(good), "--set", "path=src/pay", "--set", "path_exclude=[src/pay/gen/**]"]) == 0
    main(["index", "--bundle", str(good), "--write"])
    assert main(["validate", str(good), "--strict"]) == 0
