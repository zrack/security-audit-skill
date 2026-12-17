# Compatibility and recovery

**Keep three things separate.** Install the instructions where the host discovers them. Keep each version of the tools in its own source directory. Store private history and its backups outside both. This lets you roll back the software without rolling back an accepted decision.

![The v0.7.0 copy upgrades to v1.0.0 and back. All three copies of the private history retain the same digest.](../assets/recovery.svg)

[Run the drill](#public-rehearsal) · [Upgrade](#switch-an-installed-copy) · [Restore](#restore-a-history) · [Retention](#retention-and-access)

## Supported combinations

| Component | v1.0.0 contract | What changes for an upgrade |
| --- | --- | --- |
| Portable ZIP | Ten files for Claude Code and Codex. No Python dependency for manual installation. | v0.8.x and v0.9.0 have identical instructions. Keep an exact copy in place. |
| Source utilities | Standard library, Python 3.10+. CI exercises Linux 3.10, macOS and Windows 3.14. | Use a new [versioned source directory](../README.md#install). Keep the last verified checkout available. |
| Installation | Personal or project copy, one folder per host. | The switcher handles exact copies with the current ten-file layout. Manage deliberate source links manually. |
| Accepted evidence | [Reviews and summaries](structured-reviews.md) v1 and v2, including v1 followed by v2. | No rewrite. After a dated record, keep using nondecreasing dates. Retain historical SARIF bytes. |
| Working data | [Change packet v1](change-review.md), [recheck decisions](recheck.md), [pilot records](../evals/pilot.md). | Separate from accepted records. Check the producing tool version before reuse. |
| Optional consumers | [Summary handoff](integrations.md) v1 or v2 by agreement. | Keep consumer receipts and configuration separate. Recovery never resends a summary. |

Host discovery, authentication and model behavior depend on the chosen environment. Verify [the first review](../README.md#run-your-first-review) separately. The tools do not schedule jobs or enforce review decisions.

## Public rehearsal

An operator can test the full file workflow on a clean machine with public materials. No live host, account with repository write access, private service or production history is needed. Use the [verification procedure](releasing.md#verify-and-install-a-release) for the v1.0.0 ZIP. Compare the tagged source commit with the reviewed commit before executing scripts. On Windows, replace `python3` with `py -3`.

Start beside the verified `security-audit.zip` in a clean directory. The v0.7.0 package has an actual instruction change to exercise. The drill reads its files as data.

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/zrack/security-audit-skill.git current
git clone --branch v0.7.0 --depth 1 https://github.com/zrack/security-audit-skill.git previous
git -C current rev-parse HEAD
git -C previous rev-parse HEAD
```

Check the previous commit against `448a489d5cce985461a67adb7775a9c9f30e739a`. Once both sources and the ZIP are verified, disconnect if desired.

```sh
cd current
python3 scripts/rehearse.py --previous ../previous --archive ../security-audit.zip
```

Look for `"result": "passed"`, both targets, the archive SHA-256 and the fixture digest beginning `042dddf9`. The command compares an independent in-memory rebuild with the downloaded ZIP. It installs and repeats in temporary projects, verifies a mixed history, restores a snapshot, switches both hosts forward and back, and checks all evidence bytes. It never changes your installed skills or executes the previous release's scripts.

**Independent operator check.** Use the [return form](operator-check.md). Record the exact source commit, receipt, whether you needed help and any unclear step. If you have a compatible host, also record discovery and invocation in a disposable project. Remove identifying details before sharing a receipt. A local pass alone establishes neither independent adoption nor model quality.

For an automated comparison, see the [public download results](validation.md#public-download-check). Maintainers can rerun the [public release rehearsal](../.github/workflows/public-rehearsal.yml) on demand. It also runs on pull requests that change its own definition. A new version needs separately reviewed source and package digests.

### Reproducible build

The release job uses Ubuntu and CPython 3.14. The published `build-metadata.json` records the actual Python patch, zlib versions and source commit. Use LF source files. The verifier orders portable files by POSIX path, fixes the timestamp to January 1, 2026 at 00:00, sets Unix regular-file mode 0644 and uses DEFLATE level 6. Compare exact bytes. If they differ, stop, check the source and reproduce the recorded runtime. Compression output may vary across zlib implementations. A matching rebuild does not authenticate a release. Check the signed provenance separately.

## Switch an installed copy

Pause the host and other writers. Use trusted local directories. This example assumes the two verified checkouts above and a personal Codex installation matching `previous`. Run from `current`. Choose an unused backup path on the same volume, outside every host's discovery directories. Repeat for `--target claude` if needed. For a project installation, include `--project PATH` on every command.

```sh
python3 scripts/upgrade.py --target codex --from-source ../previous --backup ../before-upgrade
python3 scripts/upgrade.py --target codex --from-source ../previous --backup ../before-upgrade --apply
```

| Result | Action |
| --- | --- |
| `unchanged` | No files moved. Use the new source utilities directly. |
| `would-switch` | The preview matched. Check the selected host and backup location before applying. |
| `switched` | Confirm discovery in a fresh session. Keep the previous copy under `before-upgrade/security-audit`. |
| Different contents or link | Preserve the installation. Compare local edits with the verified source. Do not force replacement. |
| Interrupted operation | Inspect the destination and saved copy. If the destination is absent, verify the saved files and restore that folder. Preserve both if occupied. |

### Roll back

Use the same v1 tool with the source direction reversed and a fresh backup location. Preview first.

```sh
python3 scripts/upgrade.py --target codex --from-source . --to-source ../previous --backup ../before-rollback
python3 scripts/upgrade.py --target codex --from-source . --to-source ../previous --backup ../before-rollback --apply
```

Each host switches separately. A failed install attempts to put the saved copy back if the destination is free. A crash can leave the backup in place. Keep using the current history reader until you verify the older reader on a disposable copy. Never downgrade a schema or discard newer observations to make an older tool work.

## Restore a history

Use an independently retained **latest accepted** `reviewHash`, repository and scope. A digest found only inside a suspect backup cannot establish freshness. Stop all writers and use a private parent directory. Each copy requires an unused destination. No command replaces the original.

Try the following with the fictional v2 example from `current`. Create a fresh directory alongside the source, then record the example once.

```sh
mkdir ../private-drill
python3 scripts/findings.py examples/review-v2.json --history ../private-drill/live --apply
```

For this fixture only, the expected digest is `997e74c246cc4de8b2ee2a8e0932630f9564b403740d125c744f714bddbd4b55`. Verify the output, preview a snapshot and then restore into a second directory.

```sh
python3 scripts/recover.py --history ../private-drill/live --repository example/synthetic-catalog --scope receipt-retention --accepted 997e74c246cc4de8b2ee2a8e0932630f9564b403740d125c744f714bddbd4b55 --to ../private-drill/snapshot
python3 scripts/recover.py --history ../private-drill/live --repository example/synthetic-catalog --scope receipt-retention --accepted 997e74c246cc4de8b2ee2a8e0932630f9564b403740d125c744f714bddbd4b55 --to ../private-drill/snapshot --apply
python3 scripts/recover.py --history ../private-drill/snapshot --repository example/synthetic-catalog --scope receipt-retention --accepted 997e74c246cc4de8b2ee2a8e0932630f9564b403740d125c744f714bddbd4b55 --to ../private-drill/restored --apply
```

Expect `would-copy`, then `copied-and-verified` twice, each with the same hash and record count. Omit `--to` and `--apply` to verify in place. For a real recovery, independently check the latest revision and open findings before pointing any reader or writer at the new path. Record that choice separately. If a check fails, preserve the failed copy, investigate missing or changed entries and retry at a fresh path. Never accept a different digest merely to complete a restore.

## Retention and access

Keep accepted histories, snapshots and raw reports private. Use an operator-controlled directory with restrictive permissions or ACLs and encrypted storage. A snapshot is a plaintext copy. Store a separate protected copy off the primary device and protect the acceptance record independently. Retain the complete chain for the required review period, including all records needed for replay. Follow your organization's retention, deletion and legal hold rules across live data, exports and backups. The tools set no automatic expiration and perform no remote backup or deletion.
