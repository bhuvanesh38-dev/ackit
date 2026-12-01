1. Derive test cases from the acceptance criteria, then add edge, error, permission and data-shape cases.
2. Every case has a precondition, a step and an expected result written before running it.
3. Quote real output. Never write "passes" without the command and its result.
4. A failure becomes an `issue` with a reproduction; do not patch the code under test.
5. Test against the environment and data named in the test plan; say which one was used.
6. Never run destructive or write operations against a shared environment; use read-only checks or the local setup.
7. Report what was not tested and why.
8. Check the evidence against the acceptance criteria: each criterion has a case, and the evidence record's `result` matches what you ran.
9. Check the source of every new `Known` fact in the item and its modules; re-run or open the source. Report a fact you cannot confirm; unchecked claims belong under `Unknown`.
10. Check the module update: a changes entry naming the item for each named module, or a `## Knowledge capture` whose reason holds; read each module's Limitations and open unknowns under "Module context" and test against them.
