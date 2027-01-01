# Security Audit

Review a change in **Claude Code or Codex**, trace each finding to evidence and verify whether a later change fixed it. You choose the host and keep the review history under your control.

[Install](#install) · [First review](#use) · [Change review](docs/change-review.md) · [Recovery](docs/compatibility.md) · [Roadmap](ROADMAP.md)

## What's new in v1.0.0

**You can change versions without losing your review history.** Preview a switch, keep the previous installation and restore a verified snapshot into a fresh directory. Your accepted evidence stays in place.

![An upgrade from v0.7.0 to v1.0.0 and back leaves the original, snapshot and restored history at the same independently verified digest.](assets/recovery.svg)

- **Already using v0.8.x or v0.9.0?** Keep the installed instructions. Download the [v1.0.0 source](https://github.com/zrack/security-audit-skill/archive/refs/tags/v1.0.0.zip) for the new tools. No history migration is needed.
- **Evaluating the release?** [Run the public rehearsal](docs/compatibility.md#public-rehearsal) in temporary projects. [Compare the two receipts](docs/validation.md#public-download-check) or [record your first install](docs/operator-check.md).
- **Recovering a review?** [Verify the accepted digest](docs/compatibility.md#restore-a-history) before selecting a restored copy. No review result blocks a merge by default.

## Choose a starting point

| Goal | What you need |
| --- | --- |
| [Review a change](#review-your-own-project) | A compatible host and the [portable instructions](docs/releasing.md#verify-and-install-a-release) |
| [Try the change example](docs/change-review.md#try-the-example) | Python 3.10+ and the source checkout. No model or Git remote required. |
| [Compare a recheck](docs/recheck.md) | The source tools, Python 3.10+ and an independently accepted baseline |
| [Switch versions](docs/compatibility.md#switch-an-installed-copy) | Verified source directories and a fresh backup location |
| [Track multiple projects](docs/standalone.md) | Verified local histories and a browser. Reporting works offline. |
| [Connect another system](docs/integrations.md) | An authorized handoff of a versioned summary |

[Portability is a release requirement](docs/architecture.md). Continuity Ledger is the first optional integration customer. You can remove every adapter and still review, retain evidence and report locally.

## Install

Start with a working, signed-in **Claude Code or Codex** on your computer. This skill has no separate account or API setup. If you need the host first, follow the official [Claude Code quickstart](https://code.claude.com/docs/en/quickstart) or [Codex CLI setup](https://learn.chatgpt.com/docs/codex/cli).

Use the source installer below with Git and Python 3.10+. For instructions alone, the [verified ZIP](docs/releasing.md#verify-and-install-a-release) requires GitHub CLI and an archive extractor.

These are local installations. For Claude Desktop, use its local **Code** mode. For Codex, use a local desktop, CLI, or IDE session. If the host runs in WSL, a container, or a remote environment, install there. Local folders are not automatically synced to web/cloud sessions or other computers.

### 1. Download the source

Run these commands in your **terminal**, such as Terminal on macOS/Linux or PowerShell on Windows.

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/zrack/security-audit-skill.git
cd security-audit-skill
```

The version tag pins the release. Git may print a normal "detached HEAD" notice when checking out a tag.

### 2. Choose your host and install

From the checkout above, run **one** command for the host you use:

| Install for | macOS / Linux | Windows PowerShell |
| --- | --- | --- |
| Claude Code | `python3 scripts/install.py --target claude` | `py -3 scripts/install.py --target claude` |
| Codex | `python3 scripts/install.py --target codex` | `py -3 scripts/install.py --target codex` |
| Both hosts | `python3 scripts/install.py --target both` | `py -3 scripts/install.py --target both` |

Check your Python version with `python3 --version` or `py -3 --version`; it must be 3.10 or newer. If Windows provides Python through `python` instead of `py`, use `python` in the commands above.

### 3. Confirm the installation

The installer prints `Installed` and the destination for each selected host. `Already installed; unchanged` also means the files are in place. The final paths should be:

| Host | Required installed file |
| --- | --- |
| Claude Code | `~/.claude/skills/security-audit/SKILL.md` |
| Codex | `~/.agents/skills/security-audit/SKILL.md` |

Here, `~` means the home directory of the account running Python, including your user profile on Windows. The installer creates missing skill folders and copies the core instructions, seven topic references, metadata and license. It does not install scanners or change host permissions.

Next, [open the host and run your first review](#use). A successful file copy and host discovery are separate checks.

### Optional: install for one project

Use ordinary directories for the host folder and its skills folder. The installer refuses redirected parents. Personal installations above work across your local projects. To keep the skill in just one project, run the installer from this checkout with the path to an **existing** code-project folder. Quote paths containing spaces. For example, for Codex:

```sh
python3 scripts/install.py --target codex --project "/path/to/your code project"
```

In Windows PowerShell:

```powershell
py -3 scripts/install.py --target codex --project "C:\path\to\your code project"
```

Replace the example path with your project and use `--target claude` for Claude Code, or `both` for both hosts. Project installs use `.claude/skills/security-audit` and/or `.agents/skills/security-audit` inside that folder. `--project .` refers to the current directory, so using it from this checkout installs into the skill repository itself.

For a manual source-checkout installation, copy the entire `skills/security-audit` folder to your chosen host's `skills` directory. For a release ZIP, copy the extracted `security-audit` folder instead; see the [ZIP steps](docs/releasing.md#verify-and-install-a-release). Use a destination that does not already exist.

### Updating an installed copy

For a copied installation, [preview an upgrade or rollback](docs/compatibility.md#switch-an-installed-copy) against the exact source you installed. The switcher preserves the previous folder and refuses local modifications. If you deliberately linked a checkout, manage that link separately. See [release verification](docs/releasing.md).

## Use

### Run your first review

This demo assumes a personal installation. If you installed only into a project, open that project and skip to [Review your own project](#review-your-own-project).

For a quick check with included sample code, open this `security-audit-skill` checkout in your local host. In a terminal, start `claude` or `codex` from this directory. In a desktop app or IDE, select this folder and start a fresh local session.

Paste the following into **Claude Code's chat**, not your terminal shell:

```text
/security-audit Review examples/review-packet.md for security issues. Use static inspection only. Do not execute the sample or modify files. State the reviewed scope and any missing context.
```

In **Codex CLI or the IDE extension**, type `$` and select `security-audit`, or paste this into its chat:

```text
$security-audit Review examples/review-packet.md for security issues. Use static inspection only. Do not execute the sample or modify files. State the reviewed scope and any missing context.
```

In the desktop app, select **Security Audit** from the skill picker and send the same review request without the `$security-audit` prefix if that interface uses a picker instead. See the official [Codex skill guide](https://learn.chatgpt.com/docs/build-skills) for your interface.

Check that the skill appears in the host's command/skill selector: type `/` in Claude Code, or use `/skills` or `$` in Codex CLI/IDE. Start a fresh session or restart Codex if it does not appear. The response should identify `examples/review-packet.md` as the target. This is a deliberately insecure, non-runnable example; compare the result with the [illustrative report](examples/review-report.md).

### Review your own project

Open the code project you actually want reviewed and start a session there. Give the agent a real file, change, or revision range in that project. Installing this skill does not make its source checkout the default audit target.

For example, replace `src/api/uploads.ts` with an existing path in your project:

```text
/security-audit Review src/api/uploads.ts and its callers for path traversal and unsafe file handling.
```

For Codex, use `$security-audit` or its skill picker with the same request. To review uncommitted work:

```text
$security-audit Review the current working-tree changes for security issues. State the base revision, separate new issues from existing ones, and report coverage limits.
```

If your working tree is clean, choose an existing file or a commit range instead. Dependency-review example:

```text
$security-audit Review the dependency changes between main and HEAD. Verify current advisory claims where lookup is available, and distinguish affected versions from reachable application impact.
```

The skill activates for security-focused work. It is not intended to turn every implementation task or general code review into a security audit.

Use your normal host permissions. Code reading, search, diffs, authorized local tests, and current advisory lookups are useful review capabilities. This skill neither grants tools nor installs tool restrictions. See [practical host permissions](docs/host-permissions.md) for choosing the scope and checking approvals without disabling useful work.

## What it reviews

Choose a file, working tree, commit range, pull request, dependency change or repository. The review covers relevant trust boundaries, authorization, sensitive data, input handling, network access, CI permissions and agent behavior. It separates substantiated findings, questions that need evidence and optional hardening.

### Topic guides

[Application security](skills/security-audit/references/application-security.md) · [Cloud](skills/security-audit/references/cloud-security.md) · [Supply chain](skills/security-audit/references/supply-chain.md) · [Agents](skills/security-audit/references/agent-security.md) · [Evidence](skills/security-audit/references/evidence-integrity.md) · [Tests](skills/security-audit/references/test-integrity.md) · [Reporting](skills/security-audit/references/reporting.md)

## Review workflow

![The review establishes its target and revision, traces inputs across trust boundaries, checks safeguards and counterexamples, and reports supported impact, a correction, verification, and coverage limits.](assets/security-audit-workflow.svg)

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `git` or Python command is not found | Install the prerequisite for the source route, or use the verified ZIP route. On Windows, try the installed `py -3` or `python` launcher; check for Python 3.10+. |
| Git says the checkout directory already exists | Clone into a fresh folder; do not mix a new checkout into an existing directory. |
| `scripts/install.py` cannot be found | Run the installer from the cloned `security-audit-skill` directory. The portable ZIP intentionally contains no installer. |
| `Refusing to overwrite existing destination` | Inspect the existing files and [preview a version switch](docs/compatibility.md#switch-an-installed-copy). A conflict in either host prevents installation with `both`. |
| Installed, but the skill is missing | Check the exact `SKILL.md` path above, restart the session/app, and verify you installed for the same OS account and environment the host uses. Check any managed skill restrictions. |
| Skill folder contains another `security-audit` folder | Place the directory containing `SKILL.md` directly under `skills`, so the path ends in `skills/security-audit/SKILL.md`. Compare existing contents before moving files. |
| Review reports no changed files | A clean working tree has no uncommitted diff. Give an existing file or an explicit commit range. |

Host discovery details: [Claude Code skills](https://code.claude.com/docs/en/skills) and [Codex skills](https://learn.chatgpt.com/docs/build-skills).

## What to expect

A report records the reviewed target and revision, the evidence actually examined, and the limits of the review. Findings include severity, confidence, location, impact, relevant prerequisites, a concrete fix, and a verification step. Severity reflects the supported impact and its prerequisites. Confidence reflects the strength of the evidence and any material assumptions. Unresolved candidates explain the missing evidence and a bounded next check.

When reviewing interrupted tests, the report distinguishes checks that completed, checks that started and were canceled, and checks that never started. If a log ends at a case-level cancellation, the last step and individual assertion outcomes remain unknown. For a timeout repair, the report can recommend separate limits for setup, each check, and teardown, followed by both a normal run and a run under the condition that exposed the problem.

When the evidence does not support a finding, the result is **No substantiated security findings in the reviewed scope**, followed by coverage and limits. A narrow review does not justify rating the security of the whole application.

See the [synthetic example report](examples/review-report.md) for the expected format. A user-requested report format or governing workflow takes precedence over that example.

### Did this change introduce the issue?

[Advisory change review](docs/change-review.md) separates first observations from issues introduced by a change. Review skipped work, missing evidence and elapsed time before deciding what to do next.

![The renamed archive already exceeded the retention limit. One first observation, zero introduced issues.](assets/change-review.svg)

### Recheck an open finding

![A persistent issue remains open. An omitted finding withholds export. A verified fix permits an empty preview.](assets/recheck.svg)

[How to recheck a finding](docs/recheck.md) · [How to verify a change](docs/change-review.md)

### Example of evidence repair

A saved decision can cause a review inbox to discard a verified follow-up during import. The workflow pin identifies the baseline used for comparison. After recovery, that pin affects whether the reviewer can close the case.

![Restore the follow-up after verifying it against the merged case. Preserve the saved decision and pin and leave the case open. An explicit close succeeds with a matching pin and passing checks. A conflicting or missing pin keeps the case open and preserves the recovered evidence.](assets/evidence-repair-and-closure.svg)

## Run the standalone dashboard

Try the fictional example from the source checkout. Choose fresh paths in a private parent directory outside version control.

```sh
python3 scripts/findings.py examples/review-v2.json --history ../catalog-history --apply
python3 scripts/dashboard.py --history ../catalog-history --expect example/payments --output ../security.html
```

Open `security.html` locally. Expect one open finding and one missing review. See [dashboard instructions](docs/standalone.md) and [history format](docs/structured-reviews.md).

## How the repository is organized

| Location | Purpose |
| --- | --- |
| [skills/security-audit](skills/security-audit/) | Install this entire directory, including the seven guides. |
| [scripts](scripts/) and [schemas](schemas/) | Installation, upgrades, recovery, reporting, validation, packaging and data contracts |
| [examples](examples/) | Fictional [review packet](examples/review-packet.md), [report](examples/review-report.md) and [v2 record](examples/review-v2.json) |
| [tests](tests/) and [evals](evals/) | Automated tooling tests and separately graded host evaluations |

## Compare review quality

[The latest local pilot](docs/validation.md#matched-local-pilot) produced two matched pairs. All four reports missed the known test defect on operator inspection. Independent grades are pending. Keep review decisions advisory.

Start with the [four-session pilot](evals/pilot.md). See the [validation record](docs/validation.md) for the actual host, model and evidence limits.

The [36-case suite](evals/README.md#compare-three-conditions) lets an operator compare a control, a previous release and a candidate on matched tasks. The comparison keeps missing observations, invalid fixtures and regressions visible. CI checks preparation and grading logic. Live host results require separate sessions.

[What did the reports miss?](https://github.com/zrack/zrack/blob/main/experiments/failures.md#four-reviews) The engineering field manual connects this pilot to a way of checking review claims.

## Development

Run the repository checks after making changes:

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

To build a distributable package:

```sh
python3 scripts/package.py
```

Read [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance and [SECURITY.md](SECURITY.md) to report a vulnerability privately.

For instruction changes, use the [shared native-host evaluation suite](evals/README.md). Its optional standard-library helper prepares isolated cases and records explicit operator grades; it does not call providers or change host permissions.

## Limits and validation

Review quality depends on the host, supplied evidence and checks performed. Require coverage limits and disclosure of skipped advisory lookups. Obtain authorization before running untrusted code, using credentials, probing services, publishing findings or implementing fixes.

The [validation record](docs/validation.md) separates tooling checks from native-host evaluations. The [December review](docs/review-2026-12-16.md) covers known limitations and industry comparisons. No general detection rate has been established.

Created by Scott Zeitner. Released under the [MIT license](LICENSE).
