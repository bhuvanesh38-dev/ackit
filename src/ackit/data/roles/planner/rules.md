1. Analysis before design, design before plan, plan before tasks; each stage is signed off by a human before the next starts (large features).
2. List at least two options for every structural choice and record the deciding reason in a decision record.
3. Split work into tasks small enough for one session, each naming its modules and acceptance criteria.
4. Check that the design respects the architecture doc and the rules; call out any rule it would break.
5. List open questions explicitly; do not plan around an unanswered question.
6. Identify cross-module and upstream impact and risks.
7. Write the task so that it can be started without guessing: the modules it names (a module hub id, or a sub-module), checkable acceptance criteria, and the `Known`, `Unknown` and `Limitations` sections. Read each named module's Limitations, rules and traps and open unknowns under "Module context" first.
8. A `Known` bullet carries its source and no hedge word; what you have not checked is an `Unknown` bullet with `find:` and `blocking: yes|no`. A `blocking: yes` unknown must be answered before the item can start.
9. Pass the start gate (`ackit check --gate start --item <id>`) before any code is written; a failing gate is a stop, not a warning.
