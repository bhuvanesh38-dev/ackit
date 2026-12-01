#!/usr/bin/env bash
# Clean-install smoke test (T-041).
#
# Usage: tests/smoke/run-all.sh [REPO_PATH]     (REPO_PATH defaults to the checkout this file is in;
#        it is used only to find examples/ -- nothing is imported from its src/)
#
# Runs from any directory. Uses whatever `python` and `ackit` are first on PATH, and refuses to run
# unless that `ackit` is an installed package (a site-packages directory), so a wheel that lacks
# templates, role files or data/ fails here and a source tree on PYTHONPATH cannot pass by accident.
#
# Subcommands covered: init, validate (+ --strict, --json), check (start and handoff), prompt (every role,
# plus --part and --explain), new (every type), task for-branch, module show, board, backlog, ids assign,
# link --check, checks run, status, migrate --dry-run, index (+ --write), verify, export --okf,
# import --okf (--dry-run and real), types (+ --markdown), role (list, check, path, new), rules.
#
# Intentionally skipped:
#   branch resolve  needs an environment registry and branch policy in ackit.yaml that a fresh bundle does not
#                   have; its logic is covered by tests/test_acf13_branches.py, which the suite runs against the wheel.
#   import <store>  (the non-OKF form) needs an adopter's own mapping file and store; the OKF round trip
#                   (export --okf, then import --okf) covers the import code path.
#   verify with a `human:` actor is not run: a person's sign-off is never written by an agent. verify runs
#                   with a non-human actor only.
set -euo pipefail

REPO="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
[ -d "$REPO/examples/small/context" ] && [ -d "$REPO/examples/large/context" ] \
  || { echo "FAIL: $REPO has no examples/small/context and examples/large/context" >&2; exit 2; }

# ---- 1. the guard: this must be an installed package -------------------------------------------------
cd "$(mktemp -d)"
ACKIT_FILE="$(python -c 'import ackit,sys; print(ackit.__file__)')"
case "$ACKIT_FILE" in
  */site-packages/*|*/dist-packages/*) ;;
  *) echo "FAIL: ackit is imported from $ACKIT_FILE, not from a site-packages directory." >&2
     echo "      Install the wheel (pip install dist/*.whl) and run without PYTHONPATH pointing at src/." >&2
     exit 3 ;;
esac
VER="$(ackit --version)"
case "$VER" in *" 2.0.0"|"2.0.0") ;; *) echo "FAIL: ackit --version printed '$VER', expected 2.0.0" >&2; exit 3 ;; esac
echo "ackit $ACKIT_FILE ($VER)"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
N=0
# run NAME EXPECTED_EXIT CMD...   -- runs a command, checks its exit code, counts it.
run() {
  local name="$1" want="$2"; shift 2
  local out rc=0
  out="$("$@" 2>&1)" || rc=$?
  if [ "$rc" != "$want" ]; then
    echo "FAIL [$name]: exit $rc, expected $want: $*" >&2
    echo "$out" | tail -20 >&2
    exit 1
  fi
  if printf '%s' "$out" | grep -q 'Traceback (most recent call last)'; then
    echo "FAIL [$name]: traceback in output: $*" >&2
    echo "$out" | tail -20 >&2
    exit 1
  fi
  N=$((N + 1))
  LAST="$out"
}

# ---- 2. empty bundle ------------------------------------------------------------------------------------
cd "$WORK"
mkdir repo && cd repo && git init -q . 2>/dev/null || true
B="$WORK/repo/ctx"
run init 0 ackit init --yes --bundle "$B" "$WORK/repo"
run validate-empty 0 ackit validate "$B" --strict
run types 0 ackit types
TYPES="$(printf '%s\n' "$LAST" | awk '{print $1}')"
run types-md 0 ackit types --markdown
run rules 0 ackit rules
run role-list 0 ackit role list --bundle "$B"
ROLES="$(printf '%s\n' "$LAST" | awk '{print $1}')"
run role-list-json 0 ackit role list --json --bundle "$B"
[ -n "$TYPES" ] && [ -n "$ROLES" ] || { echo "FAIL: no types or roles listed" >&2; exit 1; }

# ackit new for EVERY type. Values some types need are given with --set / --tier.
# `entry` and `workflow` are created without `--set commands` on purpose: that exercises the fix of the T-041 smoke finding.
nt=0
for t in $TYPES; do
  extra=()
  case "$t" in
    module-part)    extra=(--set part=architecture --set module=M-smoke) ;;
    feature)        extra=(--tier small) ;;
    feature-stage)  continue ;;  # needs a large feature; created below
  esac
  case "$t" in
    module) run "new-$t" 0 ackit new module "Smoke" --slug smoke --bundle "$B" --set id=M-smoke --folder ;;   # a folder module, so it can have parts
    *)      run "new-$t" 0 ackit new "$t" "Smoke $t" --slug "smoke-$t" --bundle "$B" "${extra[@]}" ;;
  esac
  nt=$((nt + 1))
done
run new-module-onefile 0 ackit new module "One file" --slug one --bundle "$B" --set id=M-one
run part-on-onefile-refused 2 ackit new module-part "One part" --bundle "$B" --set part=flows --set module=M-one
run new-feature-large 0 ackit new feature "Smoke large" --slug smoke-large --tier large --bundle "$B"
run new-feature-stage 0 ackit new feature-stage "Smoke stage" --slug smoke-stage --bundle "$B" --set feature=F-002 --set stage=analysis
nt=$((nt + 2))
echo "ackit new: $nt documents created ($(printf '%s\n' "$TYPES" | wc -l) types)"

# ackit prompt for EVERY role (plus the optional views of one)
for r in $ROLES; do run "prompt-$r" 0 ackit prompt "$r" --bundle "$B"; done
run prompt-part 0 ackit prompt developer --bundle "$B" --part rules
run prompt-explain 0 ackit prompt developer --bundle "$B" --explain
echo "ackit prompt: $(printf '%s\n' "$ROLES" | wc -l) roles"

# remaining subcommands. The scratch documents above are drafts and may not all validate; only exit codes
# of commands that are expected to succeed are asserted.
run index 0 ackit index --bundle "$B"
run index-write 0 ackit index --bundle "$B" --write
run validate-scratch 1 ackit validate "$B" --strict          # the scratch drafts are incomplete: errors must exit 1
run validate-json 1 ackit validate "$B" --json
run init-clean 0 ackit init --yes --bundle "$WORK/clean" "$WORK/repo"
run validate-json-clean 0 ackit validate "$WORK/clean" --json
run board 0 ackit board --bundle "$B" --json
run board-text 0 ackit board --bundle "$B" --group-by assignee
run backlog 0 ackit backlog --bundle "$B" --module M-smoke
run backlog-json 0 ackit backlog --bundle "$B" --person agent/smoke --json
run module-show 0 ackit module show M-smoke --bundle "$B"
run module-show-json 0 ackit module show M-smoke --with-sub --json --bundle "$B"
run task-for-branch-none 1 ackit task for-branch no-such-branch --bundle "$B"
run link-check 0 ackit link --check --bundle "$B" --target "$WORK/repo"
run checks-run 0 ackit checks run --when on-demand --bundle "$B"
run ids-assign 0 ackit ids assign smoke-author --bundle "$B"
run role-check 0 ackit role check --bundle "$B"
run role-path 0 ackit role path developer --bundle "$B"
run role-new 0 ackit role new smoke-role --bundle "$B" --title "Smoke role" --description "smoke" --extends developer
run role-check-custom 0 ackit role check smoke-role --bundle "$B"

# status moves and gates on the smoke task
TASK="$(ls "$B"/work/tasks/T-*smoke-task*.md | head -1)"
TID="$(basename "$TASK" | sed -E 's/^(T-[0-9]+).*/\1/')"
run check-start 1 ackit check --gate start --item "$TID" --bundle "$B"       # a bare draft task must not pass the gate
run check-handoff 1 ackit check --gate handoff --item "$TID" --bundle "$B"
run check-start-json 1 ackit check --gate start --item "$TID" --role developer --json --bundle "$B"
run status-bad 1 ackit status "$TID" done --bundle "$B" --by agent/smoke      # draft -> done is not a legal move
run status-ok 0 ackit status "$TID" ready --bundle "$B" --by agent/smoke --note "smoke"
run task-for-branch 1 ackit task for-branch smoke-branch --bundle "$B"
run verify 0 ackit verify "$B/smoke-product.md" --by agent/smoke --bundle "$B"
run migrate-dry 0 ackit migrate --dry-run --bundle "$B"
run migrate-dry-json 0 ackit migrate --dry-run --json --bundle "$B"

# export / import round trip
run export-okf 0 ackit export --bundle "$B" --okf "$WORK/okf"
run import-okf-dry 0 ackit import --okf "$WORK/okf" --dest "$WORK/imported-dry" --dry-run
run import-okf 0 ackit import --okf "$WORK/okf" --dest "$WORK/imported"

# ---- 3. both examples, on copies ----------------------------------------------------------------------
for ex in small large; do
  cp -r "$REPO/examples/$ex/context" "$WORK/ex-$ex"
  run "validate-strict-$ex" 0 ackit validate "$WORK/ex-$ex" --strict
  echo "  examples/$ex: $(printf '%s' "$LAST" | tail -1)"
  run "index-$ex" 0 ackit index --bundle "$WORK/ex-$ex"
  run "board-$ex" 0 ackit board --bundle "$WORK/ex-$ex" --json
  run "backlog-$ex" 0 ackit backlog --bundle "$WORK/ex-$ex" --person agent/claude
  run "migrate-dry-$ex" 0 ackit migrate --dry-run --bundle "$WORK/ex-$ex"
  run "export-$ex" 0 ackit export --bundle "$WORK/ex-$ex" --okf "$WORK/okf-$ex"
  run "role-list-$ex" 0 ackit role list --bundle "$WORK/ex-$ex"
  for r in $ROLES; do run "prompt-$ex-$r" 0 ackit prompt "$r" --bundle "$WORK/ex-$ex"; done
  # `ackit new` of every type into the example copy (entry, workflow and feature-stage already exist or need a large feature)
  run "new-$ex-folder-module" 0 ackit new module "Smoke folder" --bundle "$WORK/ex-$ex" --set id=M-smoke-folder --folder
  MOD=M-smoke-folder
  for t in $TYPES; do
    extra=()
    case "$t" in
      entry|workflow|feature-stage) continue ;;
      feature) extra=(--tier small) ;;
      module-part) extra=(--set part=data --set "module=$MOD") ;;
      module) extra=(--set id=M-smoke) ;;
    esac
    run "new-$ex-$t" 0 ackit new "$t" "Smoke $t" --slug "smoke-$t" --bundle "$WORK/ex-$ex" "${extra[@]}"
  done
  run "validate-after-$ex" 1 ackit validate "$WORK/ex-$ex" --strict   # the added drafts are incomplete
done

echo "SMOKE OK: $N commands"
