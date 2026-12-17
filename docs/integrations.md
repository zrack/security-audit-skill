# Optional integrations

[Portability](architecture.md) puts the integration boundary at a versioned local file. The [standalone workflow](standalone.md) is complete without a consumer. Integrations may add project matching, private storage, approvals and views of their own.

A [restored history](compatibility.md#restore-a-history) may contain summaries a consumer already accepted. Compare its last receipt with the selected history before resuming handoff. Restoration alone authorizes no resend.

The [advisory report](change-review.md) is private working material. Do not import it as an accepted summary or use its process status to change a decision gate.

## Public contract

Read only the numbered review's `summary.json` after the operator reviews and authorizes the handoff. Validate the exact [v1](../schemas/summary-v1.schema.json) or [v2](../schemas/summary-v2.schema.json) schema. Reject unknown versions and additional fields. The summary carries repository and revision identifiers, a scope digest, sequence, review digests, coverage and transition counts. Version 2 adds a review date, severity and age buckets. Even these aggregates may be sensitive.

Group by repository and scope digest. Start at sequence 1 with a null predecessor. Check consecutive numbers, the preceding review hash and the review date order. Treat identical retries as no-ops. Reject conflicting duplicates and gaps. Reconcile open counts using new, persistent, reopened and unverified findings. Escalated findings are also persistent. A digest references the source review and cannot authenticate the sender or prove closure.

## First integration customer · Continuity Ledger

The Ledger operator uses the commands below in their own compatible Ledger checkout. These commands are optional. Its current adapter requires an existing registered project with a matching GitHub origin and a private archive outside both repositories. These restrictions apply only to that consumer.

```sh
python3 scripts/portfolioctl.py security-review PROJECT --summary SUMMARY --archive ARCHIVE
python3 scripts/portfolioctl.py security-review PROJECT --summary SUMMARY --archive ARCHIVE --apply
python3 scripts/portfolioctl.py security-review PROJECT --archive ARCHIVE
python3 scripts/portfolioctl.py security-dashboard --archive ARCHIVE --output PRIVATE/ledger.html
```

Replace PROJECT with the consumer's portfolio ID, SUMMARY with the path to a single summary, ARCHIVE with a private directory and PRIVATE with a private output folder. Preview first. Append only after verifying origin, scope, revision and digest. The Ledger stores compact observations. It receives no raw review files, source paths, SARIF, evidence or change lists. The observation cannot authorize a gate change.

## Consumer acceptance

1. Use fictional records and a disposable registry. Record a v1 review and a subsequent dated v2 review of the same scope. Keep the original scope, revision evidence and predecessor digest.
2. Preview each summary without writes. Apply in order and retry. Confirm exactly two entries. Reject an unrelated repository and a modified duplicate.
3. Compare counts in both dashboards and check that evidence text, issue IDs and source paths were excluded. Confirm the registry and gates stayed unchanged.
4. Remove the consumer from the test environment. Render the standalone dashboard again from the same histories.

Any new consumer should implement these checks against the public contracts in its own test environment. Security Audit does not import consumer code, look up its credentials or call its endpoints.
