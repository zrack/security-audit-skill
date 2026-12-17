# Security Audit roadmap

Updated December 16, 2026 · [v1.0.0 compatibility](docs/compatibility.md) · [Validation](docs/validation.md) · [Industry comparison](docs/review-2026-12-16.md)

**Keep checks advisory.** The release passed the public download check on a separate machine. Collect the [independent operator report](docs/operator-check.md) and measure review quality separately.

| Milestone | Status | Evidence or decision |
| --- | --- | --- |
| v0.8.0 | Shipped | [Offline reporting and the first optional integration](docs/standalone.md) |
| v0.8.1 | Shipped | [Pinned rechecks and approved SARIF](docs/recheck.md) |
| v0.9.0 | Shipped | [Local change planning, optional CI and incomplete-review handling](docs/change-review.md) |
| Quality pilot | Awaiting grades | [Four complete reports and two matched pairs](docs/validation.md#matched-local-pilot). No independent grades yet. |
| v1.0.0 | Shipped | [Rebuild, upgrade, verified restore and rollback](docs/compatibility.md) |
| Public download check | Passed | [Seven matching checks on macOS and a fresh Ubuntu runner](docs/validation.md#public-download-check) |
| Local host discovery | Verified | [Full instructions delivered only in the assisted projects](docs/validation.md#native-discovery-check) |
| Independent adoption | Open | [Second operator](docs/operator-check.md) records setup friction, assistance and discovery |
| v1.1.0 | Conditional | A second consumer demonstrates an unmet integration need |

[AP-001](docs/architecture.md) applies throughout. Remove every integration and the operator can still review in a compatible host, retain evidence and report offline. Continuity Ledger remains the first optional consumer.

## v0.9.0 · Advisory change review

| Decision | How to verify it |
| --- | --- |
| Can we confirm the comparison? | Check the expected base, head, repository, scope, protected digest and optional Git inventory. Reconcile stale or missing inputs. |
| Did this change introduce the issue? | Record origin evidence for each first observation. Preserve identity across moves and renames. |
| Is the review complete? | Surface skipped work, omitted paths, uncertain controls, missing host evidence and budget overruns. |
| Can CI run without granting authority? | Run the fictional [read-only example](examples/advisory-ci.yml) and compare its summary with the local result. No review outcome fails a merge. |
| What prevents recurrence? | Link reopened issues to a root cause, prevention action and regression test in the private packet. |

[Regression tests](tests/test_advisory.py) cover these decisions. The private change packet does not alter the accepted history or consumer schemas. Any future destination-specific SARIF integration needs an authorized disposable project to verify matching, moves, duplicate uploads, resolution and reopening.

## Review quality pilot

Use the [pilot procedure](evals/pilot.md) and [latest results](docs/validation.md#matched-local-pilot). Preserve unsuccessful runs, verify native invocation and obtain two independent masked grades before reporting a paired outcome. No automated grade or CI status authorizes a policy change.

1. **Grade the completed rehearsal.** Give each independent grader only the masked packet. Lock both returns before revealing conditions. Check for grading disagreements and possible clues to identity. The operator observed a missed assertion defect in all four local reports and unsupported claims. Repeat both conditions with a more capable model under a new frozen plan. Preserve the first results. Resolve errors in evidence handling before expanding.
2. If the rehearsal confirms the grading procedure works, expand to four unseen cases spanning a supported issue, an effective control, incomplete evidence and a remedial change. Use the [three-condition protocol](evals/README.md#compare-three-conditions) with unassisted, v0.7.0 and v0.8.0 runs on both hosts. That is 24 planned observations before repeats. Keep the 36 known cases separate. The v0.7.0 comparison mainly tests reporting changes.
3. Report paired wins, ties and losses by host, missed supported issues, unsupported claims, false closure, invocation failures, time and grader disagreement. Include denominators and interrupted attempts. Repeat every material difference on a new case. Publish only reviewed, redacted results.

A material win changes a maintainer decision with evidence or removes unnecessary follow-up. Expand adoption only where that benefit repeats within the agreed effort budget. Any false closure or unsupported high-impact assertion requires correction and fresh evaluation before considering blocking use. A small pilot cannot establish a general detection rate.

Any future blocking policy requires an explicit maintainer decision, a named owner, an exception process and a tested rollback.

## v1.0.0 · Compatibility and recovery

[The public drill](docs/compatibility.md#public-rehearsal) checks both host layouts, the portable ZIP, installation, a real version change, mixed histories, restoration and rollback. The [compatibility table](docs/compatibility.md#supported-combinations) covers runtimes, formats and retention. [Validation](docs/validation.md) separates automation from adoption.

**Next evidence** — Compare a second operator’s unassisted run with the [public download receipt](docs/validation.md#public-download-check). Preserve failed first attempts and record host discovery separately. If recovery fails or instructions are unclear, prioritize a corrective patch before adding adapters.

## v1.1.0 · Consumer demand

Rehearse duplicate, gap, stale and conflicting summaries with Continuity Ledger separately. Use the same fictional contract tests for a second adopter before adding an adapter. Keep credentials, policy, storage and retry handling with each consumer. Defer hosted monitoring, automatic patching and additional dashboards until maintainers can show a decision the local workflow cannot support.
