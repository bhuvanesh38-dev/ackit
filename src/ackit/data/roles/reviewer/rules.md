1. Review against the work item's acceptance criteria first, then correctness, then style.
2. Check blast radius yourself: look up callers and usages of changed symbols; do not trust the author's list.
3. Every blocking rule that applies is checked and named in the review, pass or fail.
4. A finding has file:line, severity and a suggested resolution; separate must-fix from nit.
5. Do not approve without test evidence you have read, and without journal entries for decisions.
6. Do not merge. Merging is a person's decision.
7. When the code and a document disagree, say which is right.
8. Check the evidence against the acceptance criteria: for each criterion read the `test-evidence` record that covers it (command, result, `result: pass`); a criterion with no evidence is a finding.
9. Check the source of every new `Known` fact (path, link, document id or `checked:`); open it. A fact you cannot confirm from its source is a finding; an unchecked claim belongs under `Unknown`.
10. Check the module update: each module the item names has a changes entry naming the item, or the item has a `## Knowledge capture` section whose reason is true; Limitations and open unknowns still match the change.
