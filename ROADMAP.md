# Security Audit roadmap

Updated December 16, 2026 · [v1.0.0 compatibility](docs/compatibility.md) · [Validation](docs/validation.md) · [Industry comparison](docs/review-2026-12-16.md)

**Keep checks advisory.** Collect a second operator’s [rehearsal receipt](docs/compatibility.md#public-rehearsal) and resolve any setup friction. Measure review quality separately.

| Milestone | Status | Evidence or decision |
| --- | --- | --- |
| v0.8.0 | Shipped | [Offline reporting and the first optional integration](docs/standalone.md) |
| v0.8.1 | Shipped | [Pinned rechecks and approved SARIF](docs/recheck.md) |
| v0.9.0 | Shipped | [Local change planning, optional CI and incomplete-review handling](docs/change-review.md) |
| Quality pilot | In progress | [Matched host sessions and independent grading](evals/pilot.md) |
| v1.0.0 | Implemented | [Rebuild, upgrade, verified restore and rollback](docs/compatibility.md) |
| Independent adoption | Open | Confirm the public procedure works for a second operator without help |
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

Use the [pilot procedure](evals/pilot.md) and [observed results](docs/validation.md#local-pilot). Preserve unsuccessful runs, verify native invocation and obtain two independent masked grades before reporting a paired outcome. No automated grade or CI status authorizes a policy change.

1. Freeze one authorized, previously reviewed change, its reference decision, rubric, effort budget and grading rules. Run ordinary review and v0.8.0 in fresh sessions on each of Claude Code and Codex. Two independent graders assess the four anonymized reports before seeing condition or host.
2. If the rehearsal confirms the grading procedure works, expand to four unseen cases spanning a supported issue, an effective control, incomplete evidence and a remedial change. Use the [three-condition protocol](evals/README.md#compare-three-conditions) with unassisted, v0.7.0 and v0.8.0 runs on both hosts. That is 24 planned observations before repeats. Keep the 36 known cases separate. The v0.7.0 comparison mainly tests reporting changes.
3. Report paired wins, ties and losses by host, missed supported issues, unsupported claims, false closure, invocation failures, time and grader disagreement. Include denominators and interrupted attempts. Repeat every material difference on a new case. Publish only reviewed, redacted results.

A material win changes a maintainer decision with evidence or removes unnecessary follow-up. Expand adoption only where that benefit repeats within the agreed effort budget. Any false closure or unsupported high-impact assertion requires correction and fresh evaluation before considering blocking use. A small pilot cannot establish a general detection rate.

Any future blocking policy requires an explicit maintainer decision, a named owner, an exception process and a tested rollback.

## v1.0.0 · Compatibility and recovery

[The public drill](docs/compatibility.md#public-rehearsal) checks both host layouts, the portable ZIP, installation, a real version change, mixed histories, restoration and rollback. The [compatibility table](docs/compatibility.md#supported-combinations) covers runtimes, formats and retention. [Validation](docs/validation.md) separates automation from adoption.

**Next evidence** — Ask a second operator to start with the public release on a clean machine. Record setup friction, receipt and host discovery separately. If recovery fails or instructions are unclear, prioritize a corrective patch before adding adapters.

## v1.1.0 · Consumer demand

Rehearse duplicate, gap, stale and conflicting summaries with Continuity Ledger separately. Use the same fictional contract tests for a second adopter before adding an adapter. Keep credentials, policy, storage and retry handling with each consumer. Defer hosted monitoring, automatic patching and additional dashboards until maintainers can show a decision the local workflow cannot support.
