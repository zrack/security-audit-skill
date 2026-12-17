# Four-session review pilot

**Question** — Does the skill change a maintainer's decision on the same evidence? This rehearsal tests the process on a [known historical change](cases/fixture-assertion/CHANGE.diff). It cannot estimate a detection rate.

```mermaid
flowchart TD
    F["Freeze task, six inputs and rubric"] --> C["Claude Code · control and skill"]
    F --> X["Codex · control and skill"]
    C --> V{"Verified invocation, intact input and reviewed trace?"}
    X --> V
    V -->|No| M["Record exclusion and reason"]
    V -->|Yes| B["Mask reports for two independent graders"]
    B --> D["Show paired scores and disagreements"]
```

The [latest local run](../docs/validation.md#matched-local-pilot) produced four complete reports. Keep operator observations away from graders until both submissions are locked.

## 1. Prepare

Use an approved, local source snapshot. For the original plan use v0.8.0. Its task, rubric and installed skill files must match the expected digests. Keep all run directories private, outside Git and away from existing personal or project skill installations.

```sh
python3 scripts/pilot.py prepare ../trial --source ../verified-v0.8.0
```

The command creates four separate workspaces, freezes their manifests, requests and rubric digest, and randomizes the session order in `plan.json`. Use `--inline` during preparation to append the six source files to each request for hosts with limited file tools. This delivery mode requires enough context to hold the full packet. Use a fresh directory for each attempt. Before running, record the host versions, model, effort, time limit, allowed tools and what counts as a material improvement. Preserve retries separately.

## 2. Run without sharing answers

Use fresh profiles for each condition. The control must have no accessible copy of Security Audit. The candidate must load the exact workspace copy. Within each host, keep the model and settings identical. Check a harmless short task before committing to the full packet. Distinguish a working desktop session from an authenticated, writable CLI profile.

For each entry in `plan.json`, open only its `workspace` and supply the adjacent `request.txt`. Keep all expected answers, other reports, grading materials and traces out of that workspace. Review the supplied files statically. Do not execute the reviewed code. A locally served model is a separate cohort from a hosted model. Record the actual backend, input delivery mode and any extra attachments.

Preserve the report and trace outside the workspace. Inspect the trace for actual skill loading, unexpected actions and truncation. A correct-looking answer cannot prove invocation. Keep interrupted or truncated outputs outside the grading packet. Preserve them as private diagnostics and omit `--report` from the ungraded record. Use the [recording procedure](README.md) for each session. For example, after independently confirming the control ran without the skill, the trace is clean and the report is suitable for masking, use the following Bash command with actual settings and evidence notes.

```sh
run=../trial/codex-off
python3 scripts/evaluate.py record "$run" --host-version "$runtime" --model "$model_settings" --report "$run/report.md" --trace "$run/trace.jsonl" --invocation verified --invocation-evidence "$load_evidence" --trace-review clean --trace-evidence "$trace_notes" --quality ungraded --usability not-applicable
```

If evidence is missing, use `unverified` for invocation or `unavailable` for trace review. Preserve failures and missing slots. Do not invent report or trace files. The helper never launches a model, collects credentials or infers grades.

## 3. Check progress before grading

```sh
python3 scripts/pilot.py status ../trial
```

| Slot state | Next step |
| --- | --- |
| `awaiting-record` | Check whether the host ran and save the operator record. |
| `workspace-changed` | Investigate input integrity. Retain the original, then start a fresh attempt. |
| `missing-report` | Inspect startup, time budget and output limits. Preserve the incomplete observation. |
| `unverified-or-invalid` | Resolve missing invocation evidence or invalid fixtures before comparing. |
| `ready` | Check the report for identifying content before sharing with graders. |

A healthy preflight includes a representative long request and a verified skill load. [Compare a control with a native invocation](../docs/validation.md#native-discovery-check). A command visible in the user text can remain unexpanded. Check for delivery of the actual instruction body. A short response can succeed while a longer packet times out. If the budget or input delivery changes, repeat both conditions as a new cohort.

## 4. Blind and score

```sh
python3 scripts/pilot.py blind ../trial
```

Only verified, intact reports enter `blind/`. Review each report for names, model self-identification and sensitive material **before** distributing it. The tool randomizes filenames and omits metadata. It cannot anonymize the prose. If a report identifies its condition, exclude it from blind comparison and preserve the original privately. Never share `private-key.json`, the workspace root or raw traces with graders.

Build the handoff from an allowlist. Include the ordinary task without a host command, all six public files with the license, the relevant rubric section, the anonymized reports and a blank grade sheet. Exclude names, condition labels, file timestamps that reveal run order, the mapping, raw logs and operator observations. Verify report hashes after packaging. Ask graders to flag possible identification by tone or format.

Give each independent grader the same common task, source packet, [rubric](rubric.md#fixture-assertion-blind-grading) and a separate copy of `blind/`. Have each fill in `grades.json` under a distinct grader ID. Use integers 0–2 for provenance, mapping, test defect and repair. Flag consequential unsupported claims and cite evidence in the notes. Lock both sheets before revealing the conditions.

```sh
python3 scripts/pilot.py score ../trial ../grader-a.json ../grader-b.json
```

The report keeps each grader's four scores and flags. `pairedDeltas` gives candidate minus control separately for each grader within each host. A missing or mismatched pair yields no delta. Reconcile disagreements with evidence. Keep unsupported claims and reviewer effort visible even when the score improves.

**Decision rule.** Record a win only if the review changes a decision for a supported reason or avoids unnecessary work within the agreed effort budget. A higher numerical score alone is insufficient. Move to the [unseen-case plan](../ROADMAP.md#review-quality-pilot) only after the rehearsal demonstrates reliable grading.
