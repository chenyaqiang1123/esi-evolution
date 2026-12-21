# Does the ledger advantage survive a delivery limit?

Frozen analysis plan for a secondary replay of public DC-Bench development
records. The earlier all-data aggregates were known (ledger 300 versus
ReSum-fixed 221 successful action pairs out of 800, with 445 versus 800
fitting both arms under 16 KiB). The development join, action switches and
outcome-by-size contrasts have not been calculated at freeze. This is
exploratory and has no independent confirmation set here.

## Population and stop

Use DC-Bench revision 52512929c51b722a80d0b452dd6af67c07d3f8c7 and the
existing three input locks in main 11fa414. Include every pair in the 71
development (domain, task_id) groups defined by dc_reader_gate.dev_group.
Validate file integrity, pair references, blind/state prompt equality,
choices and result rosters across the release. Only development outcomes
enter contrasts. Reject incomplete or conflicting data. One finite replay
of both methods at all existing caps, no fitting, no budget search, no
new inference, no stopping on results. Preserve invalid/error outcomes.
Neither the local-reader qualification nor the Qwen3 scope study changes.

## Primary contrast

Compare DC-Ledger (ledger_events) and ReSum-fixed (resum_fixed) on
identical tasks and the same released L2 policy. A successful pair
requires correct decisions on both A and B, whose reference sets are
disjoint. Charge the UTF-8 memory state alone per arm. At 16,384 bytes
a payload larger than the cap yields no decision credit for that arm.
No truncation or alternative inference. Count errors, missing predictions
and invalid actions as failures. All development pairs stay in the
denominator. Hypothesis H is a ledger advantage of at least five
percentage points under this rule. Freeze a stratified cluster bootstrap
(10,000 draws, Python 3.12 random.Random(20261221), domains in module
order, sorted task IDs, sample with replacement the original number of
groups within each domain, retain each sampled group's pairs, ratio of
totals, sorted draws at indices 249 and 9749). Support H descriptively
if observed delta >=5 pp and lower endpoint >0. Contradict H if upper
endpoint <5 pp. Otherwise undecided. Report paired wins/losses, ties,
domain counts and separate unlimited-reference scores. This interval
measures sensitivity to task composition only.

## Fixed diagnostics

- Same strict rule at 4,096 and 65,536 bytes. Show successes excluded by
  the cap. Also report both-fit pairs separately with wins and losses,
  to diagnose subset selection. Do not replace the primary denominator.
- One alternative at 16 KiB. Per arm take ledger if it fits, else
  ReSum-fixed if it fits, else abstain. Never use labels, the other
  arm's size, failed predictions or L1 results to choose. Recombine
  existing decisions and report the paired difference vs ReSum-fixed,
  counts by source and actual delivered bytes. This assumes both artifacts
  are available, ignores joint creation cost and makes no claim of
  equivalent total cost or a live routed run.
- Separate delivery, L1 probe recovery, and L2 behavior. For each method,
  classify valid A/B predictions as unchanged, changed with both right,
  or changed without both right. Keep invalid pairs separate. Show these
  counts overall and conditional on paired L1 recovery, before capping.
  Count byte-identical A/B memory and state bytes per method. L1 and L2
  have different readers and tasks. A changed action can still be wrong.
  The published records do not identify model internals, learned lookup,
  persistence cost, a true-state ceiling, or cross-model transfer.

This is a fixed-payload feasibility contrast on published synthetic
histories. A rejected payload might be rewritten, compressed or replaced
in an actual deployment. The cap covers neither all prompt bytes nor
storage, physical I/O, token budgets, writer cost or joules. No ESI
candidate, held-out evaluation or new model qualification is involved.
