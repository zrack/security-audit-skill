# Structured reviews and regression history

Security Audit v1.0.0 can produce a redacted [review v2](../schemas/review-v2.schema.json). The optional Python 3.10+ utility lives in the source checkout. It processes a supplied review offline. It does not scan a repository, call a model, install a hook, change permissions or publish a report. The portable skill still works without Python.

After acceptance, retain the latest `reviewHash` separately with the repository, scope and revision. [Snapshot and restore](compatibility.md#restore-a-history) the complete chain. Keep the original series intact.

Use [advisory change review](change-review.md) to distinguish introduced issues from older ones. Use [rechecks](recheck.md) for pinned regression and export decisions. Use this page to record accepted observations and interpret older archives.

## First review

Ask the skill to return a Security Audit v2 JSON object for a named scope and revision. Supply the actual review date as `reviewedOn` in YYYY-MM-DD format, a stable lowercase namespace/project label and a permanent scope ID. Read the [format rules](../skills/security-audit/references/reporting.md#structured-reviews) and inspect evidence before saving. Use one private, trusted history directory per repository and scope. Keep the input, history and any exports outside source control, public storage and uploaded build artifacts. Files can include sensitive text. The utility validates structure, not redaction or truth.

Try the [fictional record](../examples/review-v2.json) in a fresh private location. The first command previews. The second appends. The third verifies the series and prints the latest summary.

```sh
python3 scripts/findings.py examples/review-v2.json --history ../private-demo
python3 scripts/findings.py examples/review-v2.json --history ../private-demo --apply
python3 scripts/findings.py --history ../private-demo
```

Each numbered directory contains:

| File | Purpose |
| --- | --- |
| `review.json` | Canonical private review with findings, limits and verified resolutions |
| `changes.json` | Issue IDs grouped by transition, including severity increases |
| `review.sarif` | SARIF 2.1.0 for a complete scope only |
| `summary.json` | [Compact source observation](../schemas/summary-v2.schema.json) with repository, revision, scope hash, sequence, coverage, digests and counts |

**Before a replacement export**, check the matching summary. Require complete coverage and zero unverified findings. A complete review can omit an open finding without resolving it. The local SARIF can then contain zero results while the history still shows an open issue. Inspect source locations and evidence for sensitive information and verify the intended revision before authorizing any handoff.

SARIF severity maps low to note, medium to warning, and high and critical to error. Original severity remains in properties. Rule IDs group issues. A custom partial fingerprint combines repository, scope, rule and occurrence identity across line moves. Consumers may apply their own matching. Verify any external import independently. Never upload a partial review as a complete replacement. No upload is performed here.

## Subsequent reviews

Retrieve the most recent verified summary. Keep the repository and scope unchanged. Put its `reviewHash` in `previous`, supply the actual new revision, preserve occurrence IDs for the same issues and assign new IDs to independent issues. A review hash is SHA-256 over the stored canonical review bytes, including the prior digest. It does not authenticate a reviewer.

| Observation | Transition |
| --- | --- |
| First occurrence | New |
| Previously open and still present | Persistent |
| Severity rises on a persistent finding | Escalated, also counted under persistent |
| Not reported again and no verified resolution | Unverified, still open |
| Explicit resolution of an open ID with completed verification under complete coverage | Resolved |
| Recurrence of a resolved ID | Reopened |

The first observation establishes a baseline and counts every finding as new. Later reviews may cover a new revision or recheck the same revision. For a verified resolution, remove the issue from `findings` and include its ID with the observed check in `resolutions`. An outstanding question belongs in limits. Partial or blocked reviews cannot close issues. A blocked review has no current findings.

## Continuous checks

Prefer [the pinned comparison](recheck.md) for new jobs. The following command supports existing jobs that compare against the latest record in the supplied history.

Run after each authorized review in a private job with a retained, single-writer history. Supply the new JSON file and history location. Without `--apply`, CI can compare a proposed review without advancing the trusted baseline. Append only after review and preserve the directory between jobs.

```sh
python3 scripts/findings.py review.json --history ../private-history --fail-on-regression
```

| Exit | Meaning |
| --- | --- |
| 0 | Valid record with no requested blocking condition. Persistent issues may remain. |
| 2 | Input or history error, or incomplete or unverified evidence under the regression check |
| 3 | Complete comparison contains new, reopened or escalated issues |

**Keep comparison and acceptance separate.** Use the read-only command above on each candidate. Protect the accepted digest outside the candidate job. A newly linked review of the same unresolved finding after an append can return 0 because the finding is now persistent. See the [worked example](review-2026-12-16.md#two-reproduction-checks).

If incomplete evidence and a regression coexist, exit 2 takes priority. Check the summary for both. Combining `--apply` and `--fail-on-regression` appends valid observations before returning the status, including failed checks. Every run replays previous reviews and compares stored projections. Gaps, modified output, stale baselines and scope mismatches stop the operation. Keep independent backups and the trusted last digest to detect truncation or coordinated rewrites. Do not edit old records. Inspect interrupted staging directories before resuming.

## Portfolio dashboard

The [v2 summary](../schemas/summary-v2.schema.json) groups outstanding findings by last known severity and days open at the review date. Each new or reopened occurrence starts at day zero. Persistent and unverified occurrences keep their opening date. Resolutions remove them. Escalations overlap persistent counts. Keep review dates in order and use the same calendar convention across the series.

Existing [v1 reviews](../schemas/review-v1.schema.json) and [v1 summaries](../schemas/summary-v1.schema.json) replay unchanged, including their original SARIF version. Append a dated v2 review with the last digest to upgrade. Never backfill a date by editing evidence. Previously open episodes have unknown age until resolved. A dated series cannot revert to v1.

Run the [standalone dashboard](standalone.md) from the public source directory using the recorded history above. Choose a fresh private destination outside Git and the history.

```sh
python3 scripts/dashboard.py --history ../private-demo --output ../security.html
```

## Optional Continuity Ledger handoff

Continuity Ledger is the first integration customer. Its adapter consumes a summary after the local review is complete. See [consumer instructions](integrations.md) for preview, explicit append and retry. The [portability principle](architecture.md) applies to all future integrations.
