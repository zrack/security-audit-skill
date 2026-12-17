# Recheck a finding

Use `scripts/decision.py` when you need to know **what changed**, **what remains open** and **whether a replacement report is complete enough to preview**. The command reads the candidate and verifies the accepted history. It never appends a record, approves a change or uploads data.

For a base-to-head comparison with caller and test context, see [advisory change review](change-review.md). Its outcomes always remain advisory. The decision command below retains its original regression exit codes.

**Upgrading to v1.0.0** — The minimized SARIF driver now records version `1.0.0`. Generate a fresh preview and approve its exact bytes. Earlier approvals cannot authorize a changed export. Historical SARIF in accepted records retains its original format and version.

## 1. Try a read-only check

From the v1.0.0 [source distribution](https://github.com/zrack/security-audit-skill/archive/refs/tags/v1.0.0.zip), run the following with Python 3.10+. On Windows, substitute `py -3` for `python3`. Choose an unused history path for this fictional example.

```sh
python3 scripts/decision.py examples/review-v2.json --history ../demo-accepted --accepted empty --repository example/synthetic-catalog --scope receipt-retention --revision aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

Expect `decision` to be `regression`, `counts.new` to be `1` and `open` to be `1`. **Exit 3 is the expected result.** Repeat the command and the answer stays the same. No directory is created.

## 2. Compare against an accepted review

Keep the following inputs under the control of the reviewer or trusted job. Copying every expected value from the candidate defeats the check.

| Input | Trusted source |
| --- | --- |
| `--history` | Private, read-only copy of the accepted series for this repository and scope |
| `--accepted` | Last accepted `reviewHash` saved independently. Use `empty` only for a genuinely new series. |
| `--repository` and `--scope` | Stable project label and agreed scope |
| `--revision` | Full lowercase commit ID from the change being reviewed, or the equivalent 40- or 64-character revision recorded by your source system |

Set the candidate's `previous` to the accepted hash, or `null` for a new series. The tool verifies the history, compares the expected values and checks that the candidate extends that exact series. It cannot authenticate who supplied those values or prove that a reviewer inspected the named source.

```mermaid
flowchart TD
    A["Candidate review"] --> C{"Matches the approved scope, revision and history?"}
    B["Trusted inputs"] --> C
    C -->|No| D["Stop and reconcile the mismatch"]
    C -->|Yes| E{"Complete with no unverified findings?"}
    E -->|No| F["Keep unresolved findings open and withhold export"]
    E -->|Yes| G["Review changes and open counts, then preview if needed"]
```

| Check exit | Meaning | Next action |
| --- | --- | --- |
| `0` | No new, reopened or escalated findings | Read `open`. Persistent issues can remain. |
| `3` | A finding is new, reopened or more severe | Inspect the change and verify the evidence. |
| `2` with JSON | Coverage is partial or blocked, or an open ID was omitted | Read `reasons` and `counts`. Incomplete evidence takes priority over regressions. |
| `2` without JSON | Invalid input, identity mismatch, stale pin or invalid history | Read the diagnostic on standard error. Stop before accepting or exporting. |

A persistent issue that gets worse counts as both persistent and escalated. The `open` total counts it once. A prior finding stays open until a complete review supplies its ID and a verification statement in `resolutions`. The reviewer must check that statement.

## 3. Preview before sharing

`replacementEligible` describes coverage only. A report with new findings can qualify. Eligibility grants no authority to share.

1. Add `--preview-sarif` to the same check. If eligible, the JSON includes `sarif` and `approvalDigest`. Preview uses the exit codes above. Inspect the exact content privately, including paths. An incomplete review produces neither field.
2. If authorized, rerun the same command with `--approved-sarif DIGEST` **in place of** `--preview-sarif`. Supply the SHA-256 from the inspected preview. The command regenerates the payload and emits only matching SARIF bytes to standard output. A mismatch or incomplete review exits 2 without a payload. Success here means the export succeeded. Use the original check for regression status.
3. Keep the result outside version control and history. Use a new private destination and verify its digest before a separate authorized transfer. Never redirect into an existing report. A shell can truncate it even if the command fails.

The derivative retains **relative source paths, line numbers, severity, revision and digests**. It replaces identifiers with hashes and uses a fixed message. It excludes reviewer prose, evidence, resolutions, remediation and raw repository and scope names. Paths and hashes can still identify private work. An approval digest binds the exact bytes to the candidate, including its predecessor. It is neither a signature nor a permission check.

Use a dedicated SARIF category for this series. The minimized format uses `security-audit-minimal` and has no automatic destination. Test matching and closure behavior before relying on a consumer. The historical `review.sarif` is a different, private projection. Never substitute it for the preview.

## 4. Accept separately

Preserve rejected observations outside the accepted series. After approval, the history owner should repeat the check against the protected tip, confirm the candidate hash, then use the [single-writer recording procedure](structured-reviews.md#first-review). Verify the new `reviewHash` against `candidate` and retain the accepted digest independently. Stop on any discrepancy. Future checks use the new digest.

[History format](structured-reviews.md) · [Offline dashboard](standalone.md) · [Optional summary handoff](integrations.md)
