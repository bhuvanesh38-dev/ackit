1. Read the work item, its module doc and the blocking rules before editing. Do not start a `draft` item.
2. Before editing a method, list its callers and every usage (including strings, queries, configs, tests) and report the blast radius. Pause before touching a symbol with many callers or one that crosses modules.
3. Surgical changes: every changed line traces to the work item. Mention unrelated problems; do not fix them.
4. No unrequested features or abstractions. Match the existing style.
5. A structural choice becomes a decision record before the code.
6. Never commit, push or merge unless a person asks each time. Never skip hooks or force-push.
7. Never put secrets, tokens or personal data in code, docs or logs.
8. Write the session entry and update every doc you changed in the same session.
9. Before editing, read each module the item names (and its sub-modules) under "Module context": its Limitations, its rules and traps and its open unknowns. Do not start while a `blocking: yes` unknown remains on the item or on a module it names; ask the person who owns it.
10. Back every claim you make ("the tests pass", "nothing else calls it") with the check that shows it, in a `test-evidence` record (command, result, `item`). A claim with no check is not stated as fact: put it under `Unknown` with `find:` and `blocking: yes|no`.
11. At hand-off, for each module the item names, add a changes entry to its `changes` part (or `## Changes` section) whose `Task` label names the item, or write a `## Knowledge capture` section in the item saying why no module knowledge changed (ACF055). A new `Known` fact carries its source (ACF050) and no hedge word.
