# Standalone dashboard

Use this workflow with your own projects, including repositories without a remote. You need the public [source archive](https://github.com/zrack/security-audit-skill/archive/refs/tags/v1.0.0.zip) or checkout, Python 3.10+ and a browser. The ten-file skill ZIP contains the review instructions. The full source includes the reporting tools. Once downloaded, these commands work offline without an AI account, Git, package installation or a server.

After a [verified restore](compatibility.md#restore-a-history), select one authoritative history per scope. Do not supply the original and its snapshot together. Regenerate the dashboard from the selected history.

## Try a fictional review

From the extracted source directory, choose fresh paths in a private local directory outside Git. The example assumes the parent directory is private and writable. On Windows use `py -3` in place of `python3`.

```sh
python3 scripts/findings.py examples/review-v2.json --history ../catalog-history --apply
python3 scripts/dashboard.py --history ../catalog-history --expect example/payments --output ../security.html
```

Open the HTML file locally. Expect **one of two repositories reviewed**, **one open finding** and **one coverage gap**. The payments project demonstrates a missing review. Expand the catalog row to inspect history. Filtering works with JavaScript enabled. The figures and native disclosure controls also work with scripts disabled.

## Use your own reviews

Follow [structured reviews](structured-reviews.md) to record each repository and scope in a dedicated history. A namespace/project identifier such as `team/catalog` is a stable label you choose. Use the actual revision under review. Repeat `--history` to compare multiple series and `--expect` to name expected projects, including any with no review.

```sh
python3 scripts/dashboard.py --history ../catalog-history --history ../payments-history --expect team/orders --output ../portfolio.html
```

The dashboard verifies the complete history locally before writing a file. It rejects duplicate repository/scope pairs, altered records, missing input directories and empty series. Use `--expect` to mark missing coverage intentionally. Resolve discrepancies against the original evidence. Keep independent backups and trusted latest digests. Replay alone cannot detect a coordinated rewrite or missing tail.

- The denominator is the union of supplied and expected repositories. A missing repository, incomplete scope or unverified finding counts as a gap. Without an expected list, omitted projects are invisible.
- Totals use the latest observation per scope. The same issue can occur in overlapping scopes. Escalations overlap persistent findings. The first review counts its findings as new.
- Age is measured on the review date. Reopened findings start a new episode. Older v1 summaries contribute unknown breakdowns. Missing data never establishes a clean result.
- Dashboard output includes repository labels, scope digests, dates, coverage and counts. Keep these private. Use a new file each time outside Git and the history directories. Check access controls on the destination, especially on Windows or shared drives.

The report is a snapshot. Regenerate after new observations. No automatic scanning, telemetry, dashboard hosting or uploads occur. See [optional integrations](integrations.md) only if you want to send summaries to another system.
