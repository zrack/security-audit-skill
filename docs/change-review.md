# Advisory change review

Use this workflow to answer **what changed, which callers and tests need attention, and which findings the change introduced**. It reads local evidence. It never approves a merge, appends to accepted history, contacts a model or sends results.

## Try the example

From the [v1.0.0 source](https://github.com/zrack/security-audit-skill/archive/refs/tags/v1.0.0.zip), use Python 3.10+ and an unused history path. On Windows replace `python3` with `py -3`.

```sh
python3 scripts/advisory.py examples/change-v1.json --review examples/review-v2.json --history ../unused-example-history --accepted empty --repository example/synthetic-catalog --scope receipt-retention --base bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb --head aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

The [fictional packet](../examples/change-v1.json) describes a file rename. The earlier version already exceeded the retention limit. The report says `attention`, with one open finding, one first observation and **zero introduced findings**. These counts overlap. The example is self-contained and uses supplied evidence without Git.

![The same 90-day retention policy appears on both sides of a rename. One newly observed finding predates the change.](../assets/change-review.svg)

## 1. Choose the comparison

Pick a stable repository label, scope and two full lowercase commit IDs. Use the actual comparison base, such as the merge base for a pull request. Confirm the current head independently. For an existing series, use the accepted review at the base and its separately retained digest. If the base has moved, reconcile the history first.

**Local Git.** Run the planner in a trusted source checkout. The following Bash example assumes a trusted local project with both commits already available and a fresh private directory outside Git.

```sh
project=/path/to/project
base=$(git -C "$project" merge-base main HEAD)
head=$(git -C "$project" rev-parse HEAD)
python3 scripts/change_plan.py --git "$project" --base "$base" --head "$head" --repository team/catalog --scope retention --budget-seconds 60
```

The planner prints a private draft. Save it only to a new private file. It compares committed trees, detects renames and looks for filename stems in the head snapshot. Test-like paths appear separately. Matches can include comments and unrelated names. Check indirect callers, generated code, configuration and relevant tests yourself. **A draft always starts partial.**

The search uses up to 24 terms and lists up to 50 paths per group. Large or unusual changes may need a narrower scope. Missing commits, timeouts or unsupported paths require manual review. The planner neither fetches revisions nor executes the project. Only use `--git` with trusted local Git configuration.

**Files only.** Copy the example structure into your private workspace. Use the agreed base and head IDs, paths and independently supplied snapshots. Omit `--git`. The output labels this comparison `supplied` because it cannot confirm the contents of either tree.

## 2. Check the evidence

Ask your host to review the bounded change or inspect the snapshots manually. Keep the original observations. Prepare the [head review](structured-reviews.md) and the separate [change packet](../schemas/change-v1.schema.json).

| Field | What to record |
| --- | --- |
| `changes` | One entry per changed path. Add `previousPath` for a rename. Deletions use the old path. |
| `callers` and `tests` | Verified impact and relevant test evidence. If none apply, explain what you checked. A name match alone establishes neither reachability nor test success. |
| `omitted`, `skipped` and `expand` | Uninspected areas, work left undone and reasons to widen the review. Keep unresolved items visible. |
| `status` and timing | Use `completed`, `partial`, `host-unavailable` or `canceled`. Record elapsed seconds and the agreed budget for the full review. A planning time alone is insufficient. |
| `reviewHash` | Copy `candidate` from the [pinned recheck](recheck.md). It binds the canonical review bytes. Use `null` if no review exists. |
| `origins` | For each **newly observed** ID, record `introduced`, `pre-existing` or `unknown` and cite before/after evidence. Keep IDs stable across moves. |
| `followUp` | For each reopened ID, supply `rootCause`, `prevention` and `regressionTest`. Keep uncertain work incomplete. |
| `controls` | Optional web control references. Include a versioned ASVS requirement, `checked`, `omitted` or `unknown` coverage and a note. Reference syntax alone proves no compliance. |

If the host is unavailable, keep a partial packet, mark skipped work, and omit `--review`. A human can complete a separate review later. Preserve the interrupted observation.

## 3. Read the result

In the same shell, set `accepted` from a protected record. Use `empty` only when establishing a new series. Supply the agreed history directory, candidate review and inspected packet.

```sh
python3 scripts/advisory.py ../private/change.json --review ../private/review.json --history ../private/accepted --accepted "$accepted" --repository team/catalog --scope retention --base "$base" --head "$head" --git "$project"
```

| Status | What to do |
| --- | --- |
| `attention` | Inspect open issues. Review `newByOrigin` separately from persistent, reopened and escalated findings. |
| `incomplete` | Read `reasons`. Recheck identity, omitted work, unknown origins, unverified issues or exceeded budget. Missing counts mean unknown. |
| `reviewed` | No open findings in the supplied scope. Retain the coverage limits. |

All three outcomes exit **0**. Invalid command syntax and runtime failures can still produce process errors. A terminated process cannot report its own cancellation. Treat absent output as incomplete. Never use command success as merge approval.

## Private output and CI

Use `--summary-only` for counts, timing and bounded reason codes. Use `--markdown` for a compact summary table. For the example above it shows the following counts.

| Open | Introduced | Pre-existing | Unknown origin |
| ---: | ---: | ---: | ---: |
| 1 | 0 | 1 | 0 |

Origin counts cover first observations only. Both summary formats omit sensitive context. Even totals may be sensitive. The [read-only CI example](../examples/advisory-ci.yml) is opt-in and uses only the fictional packet. [Parity tests](../tests/test_advisory.py) exercise its command on Linux, macOS and Windows.

Keep real evidence private. Run trusted tools from a reviewed revision, separate from the change under review. Keep credentials, write permissions, untrusted execution and automatic comments out of the comparison job. Existing [recheck and export](recheck.md) and [consumer handoff](integrations.md) procedures remain separate.
