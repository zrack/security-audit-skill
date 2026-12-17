# Security Audit roadmap

Updated December 16, 2026 · [v0.8.1](docs/recheck.md) · [Review and industry comparison](docs/review-2026-12-16.md)

**Next up** — Run the [quality pilot](#review-quality-pilot) in working, isolated host profiles. Build opt-in change checks for v0.9.0. Keep them advisory until maintainers have evidence that the review improves their decisions.

[AP-001](docs/architecture.md) applies to every milestone. A team can remove all adapters and still review with its own host, retain its own history and report offline. Continuity Ledger remains the first optional consumer. No private service, scheduled job or external upload is required.

| Order | Milestone | What a maintainer gains | Decision to advance |
| --- | --- | --- | --- |
| Shipped | v0.8.0 | Standalone dashboard, local history and optional summary handoff | [Validation record](docs/validation.md) |
| Implemented | v0.8.1 | Read-only comparisons and approved replacement reports | [Compatibility checks](docs/validation.md#v081) |
| Started | Review quality pilot | Evidence of whether the skill changes a review decision | Publish a redacted comparison with missing runs, effort and limitations |
| Next | v0.9.0 | Opt-in advisory checks on a specific change | Local and CI decisions agree, with no implicit writes or uploads |
| Later | v1.0.0 | Stable installation, upgrade and evidence contracts | Independent installation, migration and recovery rehearsals pass |
| Conditional | v1.1.0 | Additional consumer integrations | A second adopter demonstrates a need the public files cannot meet alone |

Future versions are proposals. Installing the skill enables none of the proposed automation.

## v0.8.1 · Protect the comparison and the export

The [recheck command](docs/recheck.md) addresses the [two observed risks](docs/review-2026-12-16.md#two-reproduction-checks) without changing legacy flags. [Regression tests](tests/test_decision.py) cover these decisions.

| Test with fictional records | Required result in the new workflow |
| --- | --- |
| New, reopened or escalated finding, checked twice against one accepted digest | Same regression both times. No change to the accepted digest, even if the observation was saved separately. |
| Stale baseline, wrong scope or mismatched expected revision | Stop with the mismatch identified. No promotion or replacement export. |
| Partial, blocked, or complete with an omitted open ID | Identify incomplete evidence and withhold replacement SARIF. Retain open items. |
| Persistent finding with unchanged severity | Distinguish “no new regression” from “no open findings.” |
| Explicit resolution of the last open ID with verification evidence | A complete review is eligible for an empty replacement report after separate operator approval. |
| Archived v1 and v2 series | Replay with original bytes. A shareable derivative must stay outside the canonical series. |

The preview retains source locations and severity. It excludes free-form evidence and raw identifiers. Only an exact digest match permits output of the separate minimized report. The existing [summary contract](docs/integrations.md) remains unchanged.

## Review quality pilot

[Rehearsal status](docs/validation.md#review-quality-rehearsal) · Four matched workspaces prepared. Zero gradable reports. Repeat the rehearsal before expanding to unseen cases.

1. Freeze one authorized, previously reviewed change, its reference decision, rubric, effort budget and grading rules. Run ordinary review and v0.8.0 in fresh sessions on each of Claude Code and Codex. Two independent graders assess the four anonymized reports before seeing condition or host.
2. If the rehearsal confirms the grading procedure works, expand to four unseen cases spanning a supported issue, an effective control, incomplete evidence and a remedial change. Use the [three-condition protocol](evals/README.md#compare-three-conditions) with unassisted, v0.7.0 and v0.8.0 runs on both hosts. That is 24 planned observations before repeats. Keep the 36 known cases separate. The v0.7.0 comparison mainly tests reporting changes.
3. Report paired wins, ties and losses by host, missed supported issues, unsupported claims, false closure, invocation failures, time and grader disagreement. Include denominators and interrupted attempts. Repeat every material difference on a new case. Publish only reviewed, redacted results.

A material win changes a maintainer decision with evidence or removes unnecessary follow-up. Expand adoption only where that benefit repeats within the agreed effort budget. Any false closure or unsupported high-impact assertion requires correction and fresh evaluation before considering blocking use. A small pilot cannot establish a general detection rate.

## v0.9.0 · Advisory change review

- Accept explicit base, head, repository, scope and trusted digest through a local command. Verify the supplied revision against the intended change. Keep a local-file path for teams without a Git provider.
- Report affected callers, relevant tests, omitted areas and reasons to expand scope. Distinguish newly introduced issues from newly observed existing ones. Missing context produces an incomplete result.
- Compare identical fictional changes locally and in a read-only CI example. Cover a moved line, renamed file, stale head, missing base, canceled run and unavailable host. Show skipped work, duration and budget use. Provide a manual fallback and keep the default free of provider calls.
- Before supporting a specific SARIF destination, use an authorized disposable project to check identity across moves, reruns, resolution and reopening. Document any duplicates. A successful schema check alone is insufficient.

Keep checks advisory by default. Any blocking policy needs a separate decision supported by the pilot, a named owner, an exception process and a tested rollback.

For recurring issues, link the root cause to a prevention action and regression test. Pilot optional versioned ASVS references for web reviews with explicit coverage gaps. Keep both additions in the private report until there is a demonstrated need to change a shared schema.

## v1.0.0 · Compatibility and recovery

Rebuild the published ZIP independently, verify provenance and document the supported build environment. Test fresh installs and upgrades on the supported OS matrix. Exercise old and new histories, restore from a known digest and demonstrate rollback without rewriting evidence. Publish a compatibility table covering the instruction ZIP, optional source tools, Python versions, schemas and retention expectations. Have an independent adopter complete the workflow using only public materials.

## v1.1.0 · Consumer demand

Rehearse duplicate, gap, stale and conflicting summaries with Continuity Ledger separately. Use the same fictional contract tests for a second adopter before adding an adapter. Keep credentials, policy, storage and retry handling with each consumer. Defer hosted monitoring, automatic patching and additional dashboards until maintainers can show a decision the local workflow cannot support.
