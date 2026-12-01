"""F-007 / T-041 smoke findings: `ackit new entry|workflow` without `commands`, and `import --okf --dry-run` writing nothing."""
import pytest

from ackit.cli import main


@pytest.mark.parametrize("kind", ["entry", "workflow"])
def test_new_entry_and_workflow_need_no_commands_value(good, kind, capsys):
    assert main(["new", kind, f"A {kind}", "--bundle", str(good), "--slug", f"extra-{kind}"]) == 0
    out = capsys.readouterr()
    assert "Traceback" not in out.out + out.err


def test_import_okf_dry_run_writes_nothing(good, tmp_path, capsys):
    okf, dest = tmp_path / "okf", tmp_path / "dest"
    assert main(["export", "--bundle", str(good), "--okf", str(okf)]) == 0
    assert main(["import", "--okf", str(okf), "--dest", str(dest), "--dry-run"]) == 0
    assert not dest.exists()
    assert "dry run: nothing written" in capsys.readouterr().out
    assert main(["import", "--okf", str(okf), "--dest", str(dest)]) == 0          # the real import still works afterwards
    assert any(dest.iterdir())


def test_import_okf_dry_run_still_refuses_a_non_empty_destination(good, tmp_path):
    okf, dest = tmp_path / "okf", tmp_path / "dest"
    assert main(["export", "--bundle", str(good), "--okf", str(okf)]) == 0
    dest.mkdir()
    (dest / "x.md").write_text("x")
    assert main(["import", "--okf", str(okf), "--dest", str(dest), "--dry-run"]) == 2
