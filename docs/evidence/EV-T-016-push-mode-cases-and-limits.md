---
type: test-evidence
title: 'Evidence for T-016: push-mode cases and the wrapper limits'
item: T-016
result: pass
status: final
generated:
  by: ackit-dev/agent
  at: '2026-11-23T16:00:00Z'
---

## Commands

```bash
.venv/bin/python <the adopter overlay's equivalence/harness.py> --source-store <store root> --cases <the push-mode cases>
.venv/bin/python <the adopter overlay's equivalence/harness.py> --source-store <store root> --cases <commit-mode, push-mode, limits and smoke cases>
ACKIT_BETA_STORE=<store root> .venv/bin/python -m pytest -q
.venv/bin/ackit validate docs --strict
```

## Results

```
push-mode cases on the real store source: all pass in both routes
all case files together: every commit-time and push-time case passes; the run lists no check as skipped in every case
full suite with the store path set: 353 passed, 1 skipped
```

Nothing is pushed: the gate only reads the refs it is given on standard input. The tracker is a stand-in on a loopback port that the harness starts and answers per case (an open, a merged, a missing pull request, a server error); the token file exists only in the cases that name one, and the run refuses to start if the tracker address is anything but a plain loopback address. The harness's own pushes (a store branch to the scratch origin, and the clean-up of extra branches between cases) go only to the scratch origin, which the safety guard checks first, and skip the hooks.

Each push-time check has firing and clean cases in both routes: checks that look up a pull request (not on origin, unpushed commit, no token, no pull request, lookup fails, an open pull request without a real session entry, a push that would replace remote commits) and checks on remote history (a push that would replace remote commits, a delete of an unmerged remote branch), with fast-forward and merged-branch cases as the clean side. The build check ran against a stub build command (fails and succeeds).

The cases that reach the tracker also assert that each route made exactly one request, for the context branch's pull requests. The real build was not run; that is recorded here and is not proven.

## The wrapper's limits

Measured on the full scratch copy of the store (every shared and project file, from `git archive HEAD`). The kit's default timeout is 120 seconds (the adopter's push entries set a longer one); its output cap is the last 64 KiB of the gate's raw output. The cap applies to the raw output, so the figure that matters is the direct route's; the kit route's figure is the size of its JSON report, in which control characters are escaped, so it is larger (the run prints both and says which is which).

The slowest commit-time run took a few seconds in both routes and the largest raw gate output was under the cap, with the kit JSON report larger than the raw output. Push-time runs were well under a second. Measured once by hand with the same case written for larger commits (not kept as cases, because above the cap the routes differ by design): output just under the cap, then over it, where the kit keeps only the last 64 KiB, so the two routes differ.

Reading: a bad document costs about 340 bytes of gate output and about 30 ms, so the kit's 64 KiB output cap is reached at about 190 such documents and the 120-second timeout is far away (400 documents took 12 seconds). When the cap bites, the beginning of the output is lost and the end is kept; the harness refuses a run with no verdict section, so a loss of that kind is reported, not silent. The shipped case uses a size about 20% under the cap, so the case does not depend on the length of the scratch path. The real build is not measured: the gate's own comment gives its duration, within the push entries' timeout.

## Sibling scripts through the temporary link

The kit route runs the gate through a link in a temporary folder. The gate finds its sibling scripts with the real path of the link, and this was exercised, not assumed: a commit-time check's script, a second commit-time check's script and the push guard script all ran and gave the expected result in the kit route.

## Coverage

No check is skipped in every case. Some checks are shown only through the gate's hint lines (its warnings for them are never printed; see the F-003 journal). Not proven: the real build (stubbed), the real tracker (the stand-in answers; the API's real shape was taken from the guard's own query and parsing, not from a live call), and the emergency-skip path of the push guard, which is not exercised on purpose.
