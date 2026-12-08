"""Gates an orchestrator (or a person) calls before starting and before handing off a work item."""
from __future__ import annotations

from dataclasses import dataclass, field

from .bundle import Bundle, Doc, as_list, section_body
from . import knowledge, views
from .exempt import is_exempt
from .statuses import GATE_DEFAULT, GateConfigError, category_of, closes_with_evidence as _closes_with_evidence, evidence_of, gate_for, handoff_status_ok, set_for
from .validate import trees_config, validate


@dataclass
class Check:
    name: str
    level: str  # pass | warn | fail
    detail: str


@dataclass
class GateResult:
    gate: str
    item: str
    checks: list[Check] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(c.level == "fail" for c in self.checks)

    def as_dict(self) -> dict:
        return {"gate": self.gate, "item": self.item, "passed": self.passed,
                "checks": [c.__dict__ for c in self.checks]}


def _set(b: Bundle, doc: Doc) -> dict | None:
    return set_for(doc, b.config, b.registry)


def start_status_ok(sset: dict, status: str | None, planner: bool = False) -> bool:
    """Start gate, read from the document's resolved status set (ADR-0022): the status is in the `in-progress` category, or is `open`
    and has a legal transition into an `in-progress` status (core set: `ready` yes, `draft` no). A planner may also start the set's initial status."""
    if not status:
        return False
    cat = category_of(sset, status)
    if cat == "in-progress":
        return True
    if planner and status == sset.get("initial"):
        return True
    nxt = sset.get("transitions", {}).get(status) or []
    return cat == "open" and any(category_of(sset, n) == "in-progress" for n in nxt)


def _need(sset: dict, pick) -> list[str]:
    return sorted(str(v) for v in sset["values"] if pick(v))


def _is_done(b: Bundle, dep: Doc) -> bool:
    """A dependency is done when its status is closed with `evidence: required` in its own status set (a cancelled one is not)."""
    ss = None if dep.err or not dep.type else _set(b, dep)
    return bool(ss and dep.status and _closes_with_evidence(ss, dep.status))


def related_paths(b: Bundle, item: Doc) -> set[str]:
    paths = {item.rel, "AGENTS.md", "index.md"}
    for k in ("modules", "depends_on", "feature"):
        for r in as_list(item.meta.get(k)):
            d = b.resolve(str(r))
            if d:
                paths.add(d.rel)
    for d in b.docs:
        if d.type == "feature-stage" and str(d.meta.get("feature")) == item.id:
            paths.add(d.rel)
        if d.type in ("test-evidence", "review", "handoff", "journal") and item.id in {str(d.meta.get("item")), str(d.meta.get("about"))}:
            paths.add(d.rel)
        if d.type == "rule":
            paths.add(d.rel)
    return paths


def check_gate(b: Bundle, gate: str, item_ref: str, role: str | None = None, now=None) -> GateResult:
    res = GateResult(gate, item_ref)
    add = lambda n, lvl, d: res.checks.append(Check(n, lvl, d))
    item = b.resolve(item_ref)
    if not item:
        add("item-exists", "fail", f"no work item '{item_ref}' in the bundle")
        return res
    add("item-exists", "pass", item.rel)
    if role:
        from .roles import load_role
        try:
            rd = load_role(b, role)
            add("role-participates", "pass" if gate in (rd.profile.get("gates") or []) else "warn",
                f"role {role} gates: {rd.profile.get('gates') or []}")
        except LookupError as e:
            add("role-known", "fail", str(e))
    spec = b.type_spec(item.type) or {}
    if spec.get("status_set") != "work":
        add("item-is-work", "fail", f"type {item.type} is not a work item")
        return res
    sset = _set(b, item)
    issues = [i for i in validate(b, now=now, only=related_paths(b, item)) if i.severity == "error"]
    add("scoped-validation", "fail" if issues else "pass",
        "; ".join(f"{i.code} {i.path}: {i.message}" for i in issues[:5]) if issues else "no errors in the item, its stages, modules and rules")
    if gate == "start":
        ok = start_status_ok(sset, item.status, role == "planner")
        starts = _need(sset, lambda v: start_status_ok(sset, v, role == "planner"))
        add("status", "pass" if ok else "fail", f"status is '{item.status}', need one of {starts} (in-progress category, or open with a transition into one)")
        ac = section_body(item.body, "Acceptance criteria")
        if item.type in ("task", "issue", "feature") and not (item.meta.get("tier") == "large" and item.type == "feature"):
            if item.type != "issue":
                add("acceptance-criteria", "pass" if ac else "fail", "present" if ac else "Acceptance criteria section missing or empty")
        deps = [(r, b.resolve(str(r))) for r in as_list(item.meta.get("depends_on"))]
        bad = [str(r) for r, d in deps if not d or not _is_done(b, d)]
        add("dependencies-done", "fail" if bad else "pass", f"not done: {bad}" if bad else "all dependencies done")
        mods = [str(m) for m in as_list(item.meta.get("modules"))]
        miss = [m for m in mods if not b.resolve(m)]
        add("modules-resolve", "fail" if miss else "pass", f"unknown modules {miss}" if miss else (f"{len(mods)} module(s)" if mods else "no modules named"))
        blocking = [] if is_exempt(b, item) else [(item.id or item.rel, u) for u in knowledge.blocking_unknowns(item)]
        for r in as_list(item.meta.get("modules")):
            m = b.resolve(str(r))
            if m is not None and m.type == "module":
                depth = trees_config(b.config)[0]["max_depth"] - 1                      # a root is depth 1, so no sub-module is deeper
                tree = [m] + [sub for sub, _d in views.subtree(b, m.id, depth)]          # the item's modules' whole subtree (developer rule 9) and their parts (ADR-0034)
                blocking += [(d.id or d.rel if d.type == "module" else d.rel, u) for d, _o, u in views.scope_unknowns(b, tree) if u.blocking]
        add("blocking-unknowns", "fail" if blocking else "pass",
            "; ".join(f"{w}: {u.bullet.text[:60]}" for w, u in blocking) if blocking else "no `blocking: yes` unknown on the item, its modules, their parts or their sub-modules")
        unver = [r.id for r in b.of_type("rule") if r.meta.get("severity") == "blocking" and r.status != "stable"]
        add("blocking-rules-verified", "warn" if unver else "pass", f"draft blocking rules (not human-verified): {unver}" if unver else "all blocking rules are stable")
    elif gate == "handoff":
        try:
            on = list(gate_for(item, b.config)["on"])
        except GateConfigError:
            on = list(GATE_DEFAULT["on"])                     # a wrong gate block is ACF047 and refuses the move; the check itself reads the default list
        ok = handoff_status_ok(sset, item.status, on)
        hand = _need(sset, lambda v: handoff_status_ok(sset, v, on))
        add("status", "pass" if ok else "fail", f"status is '{item.status}', need one of {hand} (in-progress category, with a transition into a closed status that needs evidence or into one of status_gate.on {on})")
        unk = [] if is_exempt(b, item) else knowledge.unknowns(item)
        blocking = [u for u in unk if u.blocking]
        others = [u for u in unk if not u.blocking]
        add("blocking-unknowns", "fail" if blocking else "pass",
            "; ".join(u.bullet.text[:60] for u in blocking) if blocking else "no `blocking: yes` unknown on the item")
        if others:
            add("open-unknowns", "warn", f"{len(others)} unknown(s) remain: " + "; ".join(u.bullet.text[:60] for u in others))
        ev = [e for e in b.of_type("test-evidence") if item.id in as_list(e.meta.get("item"))]
        good = [e for e in ev if e.meta.get("result") == "pass"]
        add("test-evidence", "pass" if good else "fail", f"{len(good)} passing record(s)" if good else ("evidence exists but none passes" if ev else "no test-evidence record with item: " + str(item.id)))
        ss = [s for s in b.of_type("session") if str(s.meta.get("item")) == item.id or item.id in s.body]
        add("session-entry", "pass" if ss else "fail", f"{len(ss)} session log(s) mention it" if ss else "no session entry mentions the item")
        jr = [j for j in b.of_type("journal") if str(j.meta.get("about")) == item.id]
        add("journal", "pass" if jr else ("fail" if item.type == "feature" else "warn"), "journal present" if jr else "no journal for this item")
        rv = [r for r in b.of_type("review") if item.id in as_list(r.meta.get("item"))]
        blocked = [r.rel for r in rv if r.meta.get("verdict") == "blocked"]
        if blocked:
            add("review", "fail", f"blocked review: {blocked}")
        else:
            add("review", "pass" if rv else "warn", f"{len(rv)} review record(s)" if rv else "no review record yet (needed before done)")
        if item.type == "feature":
            tasks = [t for t in b.of_type("task") if str(t.meta.get("feature")) == item.id]
            lacking = sorted({i.path for i in validate(b, now=now, only={t.rel for t in tasks}) if i.severity == "error" and i.code in ("ACF054", "ACF055")})
            add("module-record", "fail" if lacking else "pass",
                f"the module documents do not yet record these tasks (ACF054/ACF055): {lacking[:5]}" if lacking else "every task of the feature is recorded in the module documents")
        sec = [r for r in rv if r.meta.get("role") == "security"]
        add("security-review", "pass" if sec else "warn", "security review present" if sec else "none (needed when the change touches auth, input or data)")
    else:
        add("gate", "fail", f"unknown gate '{gate}'")
    return res


def _is_small(b: Bundle, doc: Doc) -> bool:
    """A task whose points are at or below `points.auto_start_max` (the size that already needs no sign-off): with `status_gate.skip_small` it needs no hand-off gate either."""
    from .validate import points_config
    pts = doc.meta.get("points")
    cfg, _problem = points_config(b.config)
    return doc.type == "task" and isinstance(pts, int) and not isinstance(pts, bool) and pts <= cfg["auto_start_max"]


def status_gate_result(b: Bundle, doc: Doc, new: str, now=None) -> GateResult | None:
    """The hand-off gate to run before `doc` moves to `new`, or None when no gate applies: the status gate is off for the
    document's project (`statuses.gate_for`), `new` is not in its `on` list, or the document is not a work item."""
    if (b.type_spec(doc.type or "") or {}).get("status_set") != "work":
        return None
    cfg = gate_for(doc, b.config)
    if not cfg["enabled"] or new not in cfg["on"]:
        return None
    if cfg.get("skip_small") and _is_small(b, doc):
        return None
    return check_gate(b, "handoff", doc.id or doc.cid, now=now)
