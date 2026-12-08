"""Status sets per document and the project block of `ackit.yaml` (ACF 2.0, F-006, ADR-0022 and ADR-0023).

`ackit.yaml` may carry

    projects:
      shop-api:
        repositories: [shop-api, shop-lib]    # one repository or a group of them
        status_sets: {work: {...}}            # replaces a set by name for documents whose `project` is this id
        status_gate: {enabled: true, on: [in-review, done], skip_small: true}   # skip_small: a task at or below points.auto_start_max needs no gate
    status_gate: {enabled: false, on: [in-review, done]}     # the bundle-level default; a project's keys win

A status set gains `category: {<status>: open|in-progress|closed}` and, for closed statuses, `evidence: {<status>: required|none}`.
Gates, boards and backlogs read the category, never the status name.

`set_for` is the only place that picks the status set of a document; validate, `ackit status` and `ackit verify --status` call it.
Everything here reads configuration that may be malformed, so it never raises: the problems are returned for the validator to report.
"""
from __future__ import annotations

from typing import Any

from .bundle import load_registry

CATEGORIES = ("open", "in-progress", "closed")
EVIDENCE = ("required", "none")
GATE_DEFAULT: dict[str, Any] = {"enabled": False, "on": ["in-review", "done"]}
PROJECT_KEYS = ("repositories", "status_sets", "status_gate")
KIT_WORK_TYPES = ("task", "issue", "feature")


class GateConfigError(ValueError):
    """An enabled status gate has an unusable configuration: the move is refused (the gate is never silently switched off)."""


def projects(config: dict | None) -> dict[str, dict]:
    """The `projects` block as a mapping of id to project; entries that are not mappings are left out (the validator reports them)."""
    raw = (config or {}).get("projects")
    if not isinstance(raw, dict):
        return {}
    return {str(k): v for k, v in raw.items() if isinstance(v, dict)}


def project_of(doc: Any) -> str | None:
    """The `project` a document names, or None."""
    v = doc.meta.get("project")
    return v.strip() if isinstance(v, str) and v.strip() else None


def set_for(doc: Any, config: dict | None, registry: dict | None = None) -> dict | None:
    """The status set that governs `doc`: its type's set, replaced by name by the set of the document's project when it has one.

    None when the document's type is unknown. `registry` is the bundle's merged registry (the kit's when not given).
    """
    reg = registry if registry is not None else load_registry(config)
    spec = reg["types"].get((doc.type or ""))
    if spec is None:
        return None
    name = spec.get("status_set", "doc")
    proj = projects(config).get(project_of(doc) or "")
    own = proj.get("status_sets") if proj else None
    if isinstance(own, dict) and usable_set(own.get(name)):          # an unusable project set is reported (ACF046/ACF047); the bundle's set governs
        return own[name]
    base = reg["status_sets"].get(name)
    return base if usable_set(base) else load_registry()["status_sets"].get(name, load_registry()["status_sets"]["doc"])    # an unusable bundle set is reported by ACF046; the kit's governs


def usable_set(sset: Any) -> bool:
    """A status set the lifecycle code can read: `values` (a list of names), an `initial` among them and a `transitions` mapping."""
    return (isinstance(sset, dict) and isinstance(sset.get("values"), list) and bool(sset["values"])
            and sset.get("initial") in sset["values"] and isinstance(sset.get("transitions"), dict))


def category_of(sset: dict, status: str) -> str | None:
    """The category (open, in-progress, closed) of `status` in `sset`; None when the set does not map it."""
    cat = sset.get("category")
    v = cat.get(status) if isinstance(cat, dict) else None
    return v if v in CATEGORIES else None


def evidence_of(sset: dict, status: str) -> str | None:
    """`required` or `none` for a closed status that has an `evidence` entry; None otherwise."""
    ev = sset.get("evidence")
    v = ev.get(status) if isinstance(ev, dict) else None
    return v if v in EVIDENCE else None


def normalise_gate(raw: Any) -> Any:
    """A `status_gate` block with its `on` key as a string: PyYAML (YAML 1.1) reads an unquoted `on:` as the boolean True, so
    `status_gate: {enabled: true, on: [done]}` arrives with the key True. The key name `on` is the design's; it is accepted either way."""
    if isinstance(raw, dict) and True in raw:
        out = {("on" if k is True else k): v for k, v in raw.items()}
        if "on" in raw:                                  # both spellings present: the quoted one wins, the boolean key is dropped
            out["on"] = raw["on"]
        return out
    return raw


def gate_problems(raw: Any, where: str, statuses: list[str] | None = None) -> list[str]:
    raw = normalise_gate(raw)
    if raw is None:
        return []
    if not isinstance(raw, dict):
        return [f"`{where}` must be a mapping {{enabled, on}}"]
    out = [f"`{where}.{k}` is not a known key (known: enabled, on, skip_small)" for k in raw if k not in ("enabled", "on", "skip_small")]
    if "enabled" in raw and not isinstance(raw["enabled"], bool):
        out.append(f"`{where}.enabled` must be true or false, got {raw['enabled']!r}")
    if "skip_small" in raw and not isinstance(raw["skip_small"], bool):
        out.append(f"`{where}.skip_small` must be true or false, got {raw['skip_small']!r}")
    on = raw.get("on")
    if "on" in raw and not (isinstance(on, list) and on and all(isinstance(s, str) and s for s in on)):
        out.append(f"`{where}.on` must be a non-empty list of status names, got {on!r}")
    elif statuses is not None and isinstance(on, list):
        out += [f"`{where}.on` names '{x}', which is not a status of the work set (statuses: {', '.join(statuses)})" for x in on if x not in statuses]
    return out


def gate_for(doc: Any, config: dict | None) -> dict:
    """The status gate that applies to `doc`: the defaults, then the bundle's `status_gate`, then its project's (key by key, the project wins).

    A block with a problem (ACF047 reports it) never switches an enabled gate off silently: when the gate would be enabled, or a block's
    `enabled` is itself unusable, this raises GateConfigError and the move is refused. An explicitly disabled gate stays off.
    """
    out = dict(GATE_DEFAULT)
    proj = projects(config).get(project_of(doc) or "")
    bad: list[str] = []
    unsure = False
    for where, raw in (("status_gate", normalise_gate((config or {}).get("status_gate"))), ("the project's status_gate", normalise_gate(proj.get("status_gate")) if proj else None)):
        if raw is None:
            continue
        probs = gate_problems(raw, where)
        if probs:
            bad += probs
            if not isinstance(raw, dict) or "enabled" in raw and not isinstance(raw["enabled"], bool):
                unsure = True
            raw = {k: v for k, v in raw.items() if k == "enabled" and isinstance(v, bool)} if isinstance(raw, dict) else {}
        out.update(raw)
    if bad and (out["enabled"] or unsure):
        raise GateConfigError("the status gate is configured wrongly, so the move is refused: " + "; ".join(bad))
    return out


def work_set_names(registry: dict) -> list[str]:
    """The names of the status sets used by a work type: those of task, issue and feature and of every type that uses the `work` set."""
    types = registry["types"]
    names = {types[t].get("status_set", "doc") for t in KIT_WORK_TYPES if t in types}
    names |= {s.get("status_set") for s in types.values() if s.get("status_set") == "work"}
    return sorted(names)


def project_problems(config: dict | None, registry: dict | None = None) -> list[str]:
    """What is unusable in the `projects` block and in the `status_gate` blocks (ACF047): shapes, `status_gate.on` naming a status the work
    set does not have, and, with `registry`, a project status set (outside the work sets, which ACF046 reports) that the lifecycle cannot read."""
    cfg = config or {}
    reg = registry if registry is not None else load_registry(cfg)
    wnames = work_set_names(reg)
    wset = reg["status_sets"].get("work") if "work" in wnames else None
    wvalues = [str(v) for v in wset["values"]] if usable_set(wset) else None
    out = gate_problems(cfg.get("status_gate"), "status_gate", wvalues)
    raw = cfg.get("projects")
    if raw is None:
        return out
    if not isinstance(raw, dict):
        return out + [f"`projects` must be a mapping of project id to project, got {type(raw).__name__}"]
    for pid, p in raw.items():
        where = f"projects.{pid}"
        if not isinstance(p, dict):
            out.append(f"`{where}` must be a mapping {{repositories, status_sets, status_gate}}")
            continue
        repos = p.get("repositories")
        if "repositories" in p and not (isinstance(repos, list) and all(isinstance(r, str) and r for r in repos)):
            out.append(f"`{where}.repositories` must be a list of non-empty repository names, got {repos!r}")
        ss = p.get("status_sets")
        if "status_sets" in p and not (isinstance(ss, dict) and all(isinstance(v, dict) for v in ss.values())):
            out.append(f"`{where}.status_sets` must be a mapping of status set name to status set")
        elif isinstance(ss, dict):
            out += [f"`{where}.status_sets.{n}` must be a status set with `values`, an `initial` among them and `transitions`" for n, v in ss.items() if n not in wnames and not usable_set(v)]
        own_work = ss.get("work") if isinstance(ss, dict) else None
        pvalues = [str(v) for v in own_work["values"]] if usable_set(own_work) else wvalues
        out += gate_problems(p.get("status_gate"), f"{where}.status_gate", pvalues)
    return out


def known_projects(config: dict | None, registry_repositories: tuple[str, ...] | None) -> set[str] | None:
    """The ids a `project` value may take: the keys of the `projects` block, else the registry's repository ids, else None (free text)."""
    raw = (config or {}).get("projects")
    if isinstance(raw, dict) and raw:
        return set(projects(config))          # an entry that is not a mapping is not a project (it is reported)
    return set(registry_repositories) if registry_repositories else None


def set_problems(sset: Any, where: str) -> list[str]:
    """What is missing or wrong in the `category` and `evidence` maps of a status set used by a work type (ACF046)."""
    if not usable_set(sset):
        return [f"{where} must be a status set with `values`, an `initial` among them and `transitions`"]
    values = [str(v) for v in sset["values"]]
    out: list[str] = []
    cat = sset.get("category")
    if not isinstance(cat, dict):
        return [f"{where} has no `category` map: map every status to one of {', '.join(CATEGORIES)}"]
    miss = [v for v in values if v not in cat]
    if miss:
        out.append(f"{where}.category does not map {miss}")
    out += [f"{where}.category maps '{k}', which is not a status of the set" for k in cat if k not in values]
    out += [f"{where}.category['{k}'] is {v!r}; it must be one of {', '.join(CATEGORIES)}" for k, v in cat.items() if k in values and v not in CATEGORIES]
    closed = [v for v in values if cat.get(v) == "closed"]
    ev = sset.get("evidence")
    if closed and not isinstance(ev, dict):
        return out + [f"{where} has no `evidence` map: closed statuses {closed} each need `required` or `none`"]
    ev = ev if isinstance(ev, dict) else {}
    noev = [v for v in closed if v not in ev]
    if noev:
        out.append(f"{where}.evidence does not cover the closed statuses {noev}")
    out += [f"{where}.evidence['{k}'] is {v!r}; it must be one of {', '.join(EVIDENCE)}" for k, v in ev.items() if k in closed and v not in EVIDENCE]
    out += [f"{where}.evidence has '{k}', which is not a closed status of the set" for k in ev if k not in closed]
    return out


def category_problems(config: dict | None, registry: dict) -> list[str]:
    """ACF046 over every status set a work type uses (`work_set_names`): the bundle's, after any `status_sets` replacement, and each project's."""
    out: list[str] = []
    for name in work_set_names(registry):
        out += set_problems(registry["status_sets"].get(name), f"status_sets.{name}")
        for pid, p in projects(config).items():
            ss = p.get("status_sets")
            if isinstance(ss, dict) and name in ss:
                out += set_problems(ss[name], f"projects.{pid}.status_sets.{name}")
    return out


def closes_with_evidence(sset: dict, status: str) -> bool:
    """A closed status whose `evidence` is `required`: the status that means done (a `cancelled` status with `evidence: none` is not)."""
    return category_of(sset, status) == "closed" and evidence_of(sset, status) == "required"


def handoff_status_ok(sset: dict, status: str | None, on: list[str]) -> bool:
    """Hand-off gate, read from the status set: the status is in the `in-progress` category and can legally move into a closed status
    with `evidence: required`, or into a status of the effective `status_gate.on`, or into another `in-progress` status that itself moves
    straight into such a closed status. Core set: `in-progress` and `in-review` pass, `blocked` does not (it only goes back to `in-progress`)."""
    if not status or category_of(sset, status) != "in-progress":
        return False
    trans = sset.get("transitions", {})
    for n in trans.get(status) or []:
        if closes_with_evidence(sset, n) or n in on:
            return True
        if category_of(sset, n) == "in-progress" and any(closes_with_evidence(sset, m) for m in trans.get(n) or []):
            return True
    return False


def is_pause(sset: dict, status: str | None) -> bool:
    """A status that holds work without moving it on: in the `in-progress` category and not a hand-off status (`handoff_status_ok` with no
    configured gate list). Core set: `blocked` (it only goes back to `in-progress`); `in-progress` and `in-review` are not."""
    return bool(status) and category_of(sset, status) == "in-progress" and not handoff_status_ok(sset, status, [])


def left_initial(sset: dict, status: str | None) -> bool:
    """The work has left draft: any status but the set's `initial`, a closed status with `evidence: none` (a cancelled item), or a pause
    status. Core set: `ready`, `in-progress`, `in-review`, `done` (not `draft`, `blocked`, `cancelled`). Read by ACF027 and the large-feature stage order."""
    if not status or status == sset.get("initial"):
        return False
    if category_of(sset, status) == "closed" and evidence_of(sset, status) == "none":
        return False
    return not is_pause(sset, status)


def finishing(sset: dict, status: str | None) -> bool:
    """A status at the review end: closed with `evidence: required`, or with a direct transition into one. Core set: `in-review`, `done`."""
    if not status:
        return False
    return closes_with_evidence(sset, status) or any(closes_with_evidence(sset, n) for n in sset.get("transitions", {}).get(status) or [])
