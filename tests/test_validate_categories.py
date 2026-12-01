"""F-006 round 6: ACF027, ACF032 and the large-feature stage order read the resolved status set (category, evidence, transitions)."""
from ackit.bundle import Bundle, load_registry
from ackit.statuses import finishing, is_pause, left_initial
from ackit.validate import validate
from conftest import NOW, feature, put
from test_gates_categories import cfg, work_set
from test_validate import _task

CORE = load_registry()["status_sets"]["work"]
SHIP = work_set(["todo", "doing", "qa", "shipped", "dropped"],
                {"todo": ["doing", "dropped"], "doing": ["qa", "dropped"], "qa": ["shipped", "doing"], "shipped": [], "dropped": []},
                {"todo": "open", "doing": "in-progress", "qa": "in-progress", "shipped": "closed", "dropped": "closed"},
                {"shipped": "required", "dropped": "none"}, initial="todo")


def shop(root):
    cfg(root, projects={"shop": {"status_sets": {"work": SHIP}}})


def found(root, code):
    return [i for i in validate(Bundle.load(root), now=NOW) if i.code == code]


def test_core_predicates():
    assert [s for s in CORE["values"] if left_initial(CORE, s)] == ["ready", "in-progress", "in-review", "done"]
    assert [s for s in CORE["values"] if finishing(CORE, s)] == ["in-review", "done"]
    assert [s for s in CORE["values"] if is_pause(CORE, s)] == ["blocked"]


def test_renamed_predicates():
    assert [s for s in SHIP["values"] if left_initial(SHIP, s)] == ["doing", "qa", "shipped"]
    assert [s for s in SHIP["values"] if finishing(SHIP, s)] == ["qa", "shipped"]


def test_acf027_fires_on_a_renamed_started_status(good):
    shop(good)
    _task(good, points=3, project="shop", status="doing", history=["todo", "doing"])
    assert found(good, "ACF027")


def test_acf027_quiet_for_initial_and_cancelled_like_status(good):
    shop(good)
    _task(good, points=3, project="shop", status="todo")
    assert not found(good, "ACF027")
    _task(good, points=3, project="shop", status="dropped", history=["todo", "dropped"])
    assert not found(good, "ACF027")


def test_acf027_core_ready_still_fires_and_blocked_does_not(good):
    _task(good, points=3, status="ready", history=["draft", "ready"])
    assert found(good, "ACF027")
    _task(good, points=3, status="blocked", history=["draft", "ready", "in-progress", "blocked"],
          signoff=None)
    assert not found(good, "ACF027")


def test_acf027_small_feature_on_renamed_status(good):
    shop(good)
    feature(good, status="doing", project="shop")
    assert [i for i in found(good, "ACF027") if "small feature" in i.message]


def test_acf032_fires_on_renamed_in_progress_not_on_review_end(good):
    shop(good)
    so = {"by": "human:a", "at": "2026-01-01"}
    _task(good, points=8, project="shop", status="doing", signoff=so, history=["todo", "doing"])
    assert found(good, "ACF032")
    _task(good, points=8, project="shop", status="qa", signoff=so, history=["todo", "doing", "qa"])
    assert not found(good, "ACF032")                     # like core in-review: it may reach the review end
    _task(good, points=8, project="shop", status="todo")
    assert not found(good, "ACF032")


def test_stage_order_on_renamed_statuses(good):
    shop(good)
    feature(good, tier="large", status="todo", project="shop")
    assert not [i for i in found(good, "ACF017") if "feature is" in i.message]
    feature(good, tier="large", status="doing", project="shop", history=["todo", "doing"])
    assert [i for i in found(good, "ACF017") if "feature is 'doing'" in i.message]
    feature(good, tier="large", status="dropped", project="shop", history=["todo", "dropped"])
    assert not [i for i in found(good, "ACF017") if "feature is" in i.message]


def test_stage_order_finishing_needs_test_plan(good):
    shop(good)
    feature(good, tier="large", status="qa", project="shop", history=["todo", "doing", "qa"])
    for stage, f in (("analysis", "01-analysis"), ("design", "02-design"), ("plan", "03-plan"), ("tasks", "04-tasks")):
        put(good, f"work/features/F-001-t/{f}.md", {"type": "feature-stage", "title": "s", "feature": "F-001", "stage": stage, "status": "signed-off",
                                                    "signoff": {"by": "human:a", "at": "2026"}}, "## x\n\nx")
    msgs = [i.message for i in found(good, "ACF017") if "feature is" in i.message]
    assert msgs and all("test-plan" in m for m in msgs)
