"""F-006 / T-033 (D12): role prompts that drive the work. A task that names a folder module gets, per module and sub-module, its Limitations,
its rules and traps and its open unknowns in the prompt; each role carries its duties and the universal source rule."""
import pytest

from ackit.bundle import Bundle
from ackit.cli import main
from ackit.prompt import build_prompt
from ackit.roles import kit_roles, load_role, validate_role
from conftest import NOW, put
from test_roles_prompt import PREFIX

KUL = "## Goal\n\ng\n\n## Acceptance criteria\n\n- a\n\n## Known\n\nnone\n\n## Unknown\n\nnone\n\n## Limitations\n\nnone known\n"
MOD = "## Scope\n\ns\n\n## Known\n\nnone\n\n## Unknown\n\n{unk}\n\n## Limitations\n\n{lim}\n\n## Owners\n\no\n"


@pytest.fixture
def world(good):
    put(good, "modules/pay/module.md", {"type": "module", "id": "M-pay", "title": "Payments", "path": "src/pay", "status": "draft"},
        MOD.format(unk="- Is the ledger locked at night? find: ask ops, blocking: yes\n- Which currency list? find: read the config, blocking: no", lim="Refunds are not covered."))
    put(good, "modules/pay/rules-and-traps.md", {"type": "module-part", "title": "t", "module": "M-pay", "part": "rules-and-traps"}, "# t\n\nNever round before summing.\n")
    put(good, "modules/fx/module.md", {"type": "module", "id": "M-fx", "title": "Exchange", "path": "src/fx", "status": "draft", "parent": "M-pay"},
        MOD.format(unk="- Is the rate cached? find: read `src/fx/rates.py`, blocking: no", lim="Only three currencies.") + "\n## Rules and traps\n\nRates are read once a day.\n")
    put(good, "modules/solo.md", {"type": "module", "id": "M-solo", "title": "Solo", "path": "src/solo", "status": "draft"},
        MOD.format(unk="none", lim="none known"))
    put(good, "work/tasks/T-001-t.md", {"type": "task", "id": "T-001", "title": "Change payments", "status": "ready", "modules": ["M-pay"],
                                        "history": ["draft", "ready"]}, KUL)
    put(good, "work/tasks/T-002-t.md", {"type": "task", "id": "T-002", "title": "Change solo", "status": "ready", "modules": ["M-solo", "M-nosuch"],
                                        "history": ["draft", "ready"]}, KUL)
    main(["index", "--bundle", str(good), "--write"])
    return good


def prompt(root, role="developer", item="T-001"):
    return build_prompt(Bundle.load(root), role, item)


def test_module_and_sub_module_context_is_in_the_prompt(world):
    out = prompt(world)
    assert "### Payments (M-pay)" in out and "### Exchange (M-fx) - sub-module of M-pay" in out
    assert "**Limitations:** Refunds are not covered." in out and "**Limitations:** Only three currencies." in out
    assert "Never round before summing." in out and "modules/pay/rules-and-traps.md" in out        # the part document
    assert "Rates are read once a day." in out                                                       # the section of a one-file module
    assert "- [BLOCKING] Is the ledger locked at night? find: ask ops, blocking: yes" in out
    assert "- Which currency list?" in out and "- Is the rate cached?" in out


def test_blocking_unknowns_come_first(world):
    block = prompt(world).split("**Open unknowns:**")[1]               # the module body repeats its sections above; the list is the part after this label
    assert block.index("[BLOCKING] Is the ledger") < block.index("Which currency list?")


def test_missing_traps_and_unknowns_say_so_and_unknown_module_is_skipped(world):
    out = prompt(world, item="T-002")
    assert "### Solo (M-solo)" in out
    assert "**Rules and traps:** none recorded" in out and "**Open unknowns:** none" in out and "**Limitations:** none recorded" in out
    assert "M-nosuch" not in out.split("## Module context")[1].split("## Rules that bind")[0]


def test_explain_lists_the_sub_module_and_the_part(world, capsys):
    assert main(["prompt", "developer", "--bundle", str(world), "--item", "T-001", "--explain"]) == 0
    out = capsys.readouterr().out
    assert "sub-module doc" in out and "modules/fx/module.md" in out and "rules-and-traps of M-pay" in out


def test_budget_still_fits_and_keeps_the_unknowns(world):
    out = build_prompt(Bundle.load(world), "developer", "T-001", budget=100)
    assert "[BLOCKING] Is the ledger" in out


@pytest.mark.parametrize("role", kit_roles())
def test_every_role_carries_the_source_rule(world, role):
    assert "never state a fact without its source" in prompt(world, role, "T-001")
    assert "goes under `Unknown`" in prompt(world, role, "T-001")


@pytest.mark.parametrize("role,needles", [
    ("developer", ["evidence record", "`test-evidence`", "changes entry", "## Knowledge capture", "blocking: yes", "**DEV-11**", "**DEV-12**", "**DEV-13**"]),
    ("reviewer", ["acceptance criteria", "source of every new `Known` fact", "module update", "**REV-12**", "**REV-13**", "**REV-14**"]),
    ("tester", ["acceptance criteria", "source of every new `Known` fact", "module update", "**TST-10**", "**TST-11**", "**TST-12**"]),
    ("planner", ["the modules it names", "acceptance criteria", "`Known`, `Unknown` and `Limitations`", "start gate", "**PLN-09**", "**PLN-10**", "**PLN-11**"]),
])
def test_role_duties(world, role, needles):
    out = prompt(world, role)
    for n in needles:
        assert n in out, n


@pytest.mark.parametrize("role", ["developer", "reviewer", "tester", "planner"])
def test_roles_still_validate_and_checklists_are_consecutive(world, role):
    b = Bundle.load(world)
    assert validate_role(b, load_role(b, role)) == []
    import re
    nums = [int(n) for n in re.findall(rf"\*\*{PREFIX[role]}-(\d+)\*\*", load_role(b, role).text("checklist"))]
    assert nums == list(range(1, len(nums) + 1))
    assert [i for i in __import__("ackit.validate", fromlist=["validate"]).validate(b, now=NOW) if i.code == "ACF030"] == []


# ---- F-007 / T-038: the support role reads the modules a ticket names
def test_support_prompt_has_module_context_and_duties(world):
    out = prompt(world, "support", "T-001")
    assert "### Payments (M-pay)" in out and "### Exchange (M-fx) - sub-module of M-pay" in out
    assert "**Limitations:** Refunds are not covered." in out and "Never round before summing." in out
    assert "- [BLOCKING] Is the ledger locked at night? find: ask ops, blocking: yes" in out
    for n in ["Read the module context below for each module the ticket names", "a module document is wrong or out of date", "propose an issue (`I-...`)",
              "under \"Module context\"", "**SUP-09**", "**SUP-10**"]:
        assert n in out, n


def test_support_prompt_for_a_ticket_resolution_that_names_a_module(world):
    put(world, "tickets/TR-001.md", {"type": "ticket-resolution", "id": "TR-001", "title": "Refund fails", "status": "draft", "modules": ["M-pay"]}, "# r\n")
    out = prompt(world, "support", "TR-001")
    assert "### Payments (M-pay)" in out and "**Limitations:** Refunds are not covered." in out


def test_support_without_an_item_still_works_and_security_gets_no_module_duties(world):
    assert "## Module context" not in build_prompt(Bundle.load(world), "support", None)
    sec = prompt(world, "security", "T-001")
    assert "module document is wrong" not in sec and "Read the module context below" not in sec
    from pathlib import Path
    import ackit
    for f in (Path(ackit.__file__).parent / "data/roles/security").iterdir():
        assert "module document is wrong" not in f.read_text()


def test_support_role_still_validates_and_checklist_is_consecutive(world):
    b = Bundle.load(world)
    assert validate_role(b, load_role(b, "support")) == []
    import re
    nums = [int(n) for n in re.findall(r"\*\*SUP-(\d+)\*\*", load_role(b, "support").text("checklist"))]
    assert nums == list(range(1, 11))


def test_a_blocking_unknown_in_a_part_shows_in_the_prompt(world):
    put(world, "modules/pay/flows.md", {"type": "module-part", "title": "f", "module": "M-pay", "part": "flows"},
        "# f\n\n## Known\n\nnone\n\n## Unknown\n\n- Does the settlement run twice? find: read the job, blocking: yes\n")
    put(world, "modules/fx/data.md", {"type": "module-part", "title": "d", "module": "M-fx", "part": "data"},
        "# d\n\n## Known\n\nnone\n\n## Unknown\n\n- Which rate table? find: ask, blocking: no\n")
    out = prompt(world)
    assert "[BLOCKING] Does the settlement run twice?" in out and "(modules/pay/flows.md)" in out
    assert "Which rate table?" in out                                    # the sub-module's part, under the sub-module
    pay = out[out.index("**Open unknowns:**", out.index("### Payments (M-pay)")):out.index("### Exchange (M-fx)")]
    assert pay.index("[BLOCKING] Does the settlement run twice?") < pay.index("Which currency list?")   # blocking first
