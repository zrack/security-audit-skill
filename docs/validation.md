# Validation and compatibility

## v1.0.0

[The public rehearsal](compatibility.md#public-rehearsal) uses the v0.7.0 instructions and a v1.0.0 ZIP. Existing v0.8.x and v0.9.0 users have identical portable files. An unchanged copy exercises the no-op path.

| Check | Evidence and limits |
| --- | --- |
| Install and rollback | [Compatibility tests](../tests/test_compatibility.py) install twice, switch both host layouts, verify saved copies and switch back. Modified copies, occupied paths, failed writes and late collisions are tested separately. |
| History | A fictional v1 record followed by v2 ends at `042dddf99da25d1b84a895d8c2bdbd37ebac3ead04266376b9e60ad8d08d9108`. The original, snapshot and restored files match byte for byte. Wrong scope, wrong project, stale digests and altered evidence are rejected. |
| Package | The [independent builder](../scripts/rehearse.py) reads the portable tree without calling the packager. The local build matched the prior published ZIP. Check each published build against its own signature. |
| Platform | The [CI matrix](../.github/workflows/validate.yml) runs the file workflow on Linux, macOS and Windows. The macOS Python 3.14 run passed 136 tests with one Linux-only Chrome skip. |

In a separate temporary profile, the documented upgrade and rollback restored the v0.7.0 installation byte for byte. The v0.7.0 reader replayed both the restored v2 example and the mixed v1/v2 history with matching digests.

### Public download check

On December 16, 2026 (Pacific), a [fresh GitHub-hosted Ubuntu runner](https://github.com/zrack/security-audit-skill/actions/runs/49995578278) fetched both public tags and the published v1.0.0 ZIP. It used no repository token, maintainer checkout or private infrastructure. The [workflow](../.github/workflows/public-rehearsal.yml) checked both commits and the ZIP digest before running the released tool with a disposable home. It used no pull request code as a test input.

| Environment | Python | zlib | Checks | Host layouts |
| --- | --- | --- | --- | --- |
| Local macOS | 3.14.9 | 1.2.12 | 7 of 7 | Claude Code and Codex |
| Fresh Ubuntu 24.04 runner | 3.12.3 | 1.3 | 7 of 7 | Claude Code and Codex |

Both receipts matched on rebuild, installation, repeat installation, upgrade, restoration, rollback and replay. The fresh runner's home directory remained empty.

| Verified input or output | Full value |
| --- | --- |
| v1.0.0 source | `13cb5762b18ee40a90a40addb5421cfde04eb5b0` |
| v0.7.0 source | `448a489d5cce985461a67adb7775a9c9f30e739a` |
| Portable ZIP SHA-256 | `1cb2fef9af0d4e5fdb0cbdc547a2cad7efe923d3c45bfc5de6cfe137481ae0ca` |
| Restored fixture digest | `042dddf99da25d1b84a895d8c2bdbd37ebac3ead04266376b9e60ad8d08d9108` |

**Scope.** The release operator separately verified the signature and provenance. The fresh runner checks pinned bytes. It does not launch a live host. An [independent operator report](operator-check.md) is still needed to assess unaided setup and discovery. No review quality or merge policy decision follows from these receipts.

### Native discovery check

A separate macOS check installed the public v1.0.0 tag in two disposable projects. Each client received the public example prompt in a new profile. A local endpoint inspected outgoing requests and intentionally stopped before model generation. The comparison used an ordinary request in a fresh project without the skill.

| Client | Explicit invocation | Ordinary control |
| --- | --- | --- |
| Claude Code 2.1.345 | Full instruction body present | Absent |
| Codex CLI 0.178.0-alpha.5 | Full instruction body present | Absent |

The body matched the installed `SKILL.md` after removing frontmatter and surrounding whitespace. This checks discovery and delivery only. It cannot show whether a model followed the instructions. During setup, Claude's minimal mode passed the command as text. Confirm expansion before accepting a session.

### Matched local pilot

**Four complete reports, two matched pairs, zero human score sheets.** On December 16, 2026 (Pacific), each host completed one ordinary and one assisted review of the same known [fixture assertion case](../evals/cases/fixture-assertion/CHANGE.diff). The [earlier attempt](#local-pilot) remains separate. No scores or quality improvement can be reported yet.

| Check | Result |
| --- | --- |
| Source | Frozen v0.8.0 tag `f4dcc8516dcf5fbe945bf367f0fba7a7c61946ff`. The ten installed files matched v1.0.0 exactly. |
| Clients | Claude Code 2.1.345 and Codex CLI 0.178.0-alpha.5. Both native clients loaded the full core instructions only in the assisted condition. |
| Model | Local Qwen2.5-Coder 7B through llama.cpp build 11669. Both clients used the same local model, with a fixed seed per client. No hosted Claude or OpenAI model was evaluated. |
| Limits | 24,576-token context, temperature 0.2, 1,500 output tokens and 30 minutes per session. A 10,858-token calibration input finished before the four runs. |
| Delivery | A local adapter removed tool declarations, client metadata and duplicated task text. It kept the six inline files, task and requested output format identical. Only the assisted requests included the native-loaded instruction body. No optional references or model tools were available. |
| Integrity | Four unchanged workspaces, four normal completions, no tool actions. The operator compared each answer with its local model stream. One response exceeded the requested 380 words. It was kept intact. |
| Grading | All four reports were eligible for masking. They were assigned random identifiers. Writing style can still give clues. Two independent human submissions remain outstanding. |

**Operator observation.** None of the four reports traced the fixture’s benign mention of credentials through serialization to the substring assertion. The test can fail on its own description. A report also attributed prohibited field names from the test to the fixture and another made an unsupported authentication claim. This is a static reading of a known example. No test execution, real credential exposure or live service behavior was established.

**Decision.** Keep checks advisory. Preserve this cohort and obtain two independent [blind assessments](../evals/pilot.md#4-blind-and-score). Confirm the misses and unsupported claims against the supplied lines. Repeat with a more capable model before expanding to unseen cases. Input caching, fallback model metadata in Codex and the local adapter limit interpretation. Do not rank the hosts or compare elapsed time. This sample cannot estimate a detection rate.

## v0.9.0

| Evidence | What it establishes |
| --- | --- |
| [Change review tests](../tests/test_advisory.py) | Supplied and Git comparisons, rename and line movement, stale targets, missing base, cancellation, unavailable host, budget and private output |
| [CI example](../examples/advisory-ci.yml) | The fictional comparison matches local summary output. Newly observed issues can predate the change. |
| [Pilot tests](../tests/test_pilot.py) | Synthetic operator records exercise masking, two distinct grader submissions, disagreement, missing slots and rejected changes. |
| [Compatibility](recheck.md) | Portable instructions, legacy flags, v1/v2 replay and optional summary handoff remain unchanged. |

The macOS Python 3.14 run passed 125 of 126 tests. The Linux-only Chrome test was skipped locally. An isolated source copy ran the file-only example with subprocess and network access blocked, without creating history or changing input files. The portable ZIP matched v0.8.1 byte for byte.

On December 16, 2026 the planner compared the two published Git trees for v0.8.0 and v0.8.1. It returned 13 changed entries and five candidate test paths. The resulting draft and the published example both passed the change-v1 schema. This checks planning mechanics. A reviewer still has to verify the candidates.

### Local pilot

**No paired effectiveness score.** The [rehearsal](../evals/pilot.md) reached both native CLI runtimes using local inference. It did not establish a quality improvement. Earlier [startup attempts](#review-quality-rehearsal) remain separate.

The operator used the v0.8.0 historical fixture, isolated profiles, six inline source files, a 420-second per-session budget and a 660-token generation cap. The four delivered requests matched the new helper's `--inline` output byte for byte. The local backend was Qwen2.5-Coder-0.5B-Instruct Q4_K_M on llama.cpp build 11669 with a 32,768-token context. The installed host names identify the clients only. No hosted Claude or OpenAI model was evaluated.

| Client | Control | Skill condition |
| --- | --- | --- |
| Claude Code CLI 2.1.345 | Returned an unrelated template. No usable review. | Skill available. Timed out at 420 seconds while processing input. |
| Codex CLI 0.178.0-alpha.5 | Output limit reached mid-response. | Output limit reached during repetition. |

All four workspaces passed post-run integrity checks. The operator retained one negative control for inspection and excluded three incomplete outputs. A preliminary 7B local startup exercise was canceled before a comparison. The Codex trace reported fallback model metadata. Skill presence and a response do not establish correct invocation. Neither client produced a usable control for paired scoring. No independent human grades were submitted. The two-grader tests use synthetic receipts only.

**Next run** — Preflight a full-length packet with a model capable of completing it. Capture native invocation and completion evidence, then repeat both conditions under one fixed configuration per host. Preserve the unsuccessful attempts and keep human grading separate from CI.

## v0.8.1

[Decision tests](../tests/test_decision.py) exercise repeated comparisons, escalation, reopening, omitted findings, explicit resolution, incorrect targets, altered history and exact export approval. Two archived records generated with v0.8.0 supply the reference digests for replay. The ten portable files remain unchanged.

On December 16, 2026 the macOS Python 3.14 run passed 108 of 109 tests. The Linux Chrome check was skipped locally. Four minimized reports (v1 and v2, with one or zero findings) validated against the [SARIF 2.1.0 schema](https://json.schemastore.org/sarif-2.1.0.json). Destination matching and automatic closure remain untested.

### Review quality rehearsal

The [fixture assertion case](../evals/rubric.md#fixture-assertion-blind-grading) was frozen at [v0.8.0](https://github.com/zrack/security-audit-skill/tree/v0.8.0). Each workspace received the same six input files and task. The installed conditions also received the same ten portable files. The operator retained the input manifests, order and grading rules separately. This historical case tests the procedure and cannot serve as an unseen holdout.

| Host | Planned | Observed | Gradable |
| --- | --- | --- | --- |
| Codex CLI | Ordinary review and v0.8.0 | Both stopped during local runtime startup. One diagnostic retry per condition also stopped before producing a report. | 0 of 2 |
| Claude Code CLI | Ordinary review and v0.8.0 | Neither session could start with an authenticated CLI profile. | 0 of 2 |

All six workspace integrity checks passed. No review output or independent grades were available. Leave the four planned slots unscored. Repeat in fresh, authenticated, isolated profiles and verify native invocation before blind grading. The [pilot plan](../ROADMAP.md#review-quality-pilot) describes the expansion criteria.

## v0.8.0

[Dashboard tests](../tests/test_dashboard.py) isolate public files from installed packages, host integrations and Git metadata. They reject external calls during the fictional reporting exercise, validate field minimization and test historical counts, omitted repositories, malformed histories and output boundaries. The Linux Chrome check exercises filtering, search, reset and expansion. [Consumer acceptance](integrations.md#consumer-acceptance) is separate. These checks measure workflow portability, not security detection accuracy.

A separate local exercise on December 12, 2026 used one fictional project, a v1 review and a dated v2 escalation. The first consumer previewed both summaries without writes, accepted them in order, ignored identical retries and rejected a changed repository or conflicting duplicate. Both reports counted one open high finding and one escalation. The test checked that the registry stayed byte-identical and that synthetic evidence, source path and issue ID stayed outside the consumer archive. No personal registry or live project reviews were used.

## v0.7.0

Dated review tests cover the 30 and 90 day boundaries, reopened episodes, last known severity during blocked reviews, undated history, invalid dates and downgrade refusal. The [dashboard handoff](structured-reviews.md#portfolio-dashboard) uses aggregate counts only. This release does not establish detection accuracy or run live portfolio scans.

## v0.6.0

The [structured review utility](structured-reviews.md) adds ten tests for schema constraints, relative paths, identity, prior digest checks, changed projections, incomplete coverage, explicit verification, repeated findings, SARIF mapping and exit status. The synthetic review and summary were checked with JSON Schema, and the complete synthetic export passed the SARIF 2.1.0 schema. Five sequential synthetic reviews exercised the local Ledger command, including duplicate delivery and unchanged registry state. No live findings, external code scanning upload, recurring model run or portfolio decision are implied.

## v0.5.0

The core is 1,727 whitespace-delimited words, down from 2,885. The seven topic guides ship with the core, license and interface metadata in a ten-file package. The final core SHA-256 is `316e9c6a9381f622998597b228907634cacff5c0edcfcd6247b17880648c02c5`. Compare all files when reproducing a run. Tests cover the publisher's exact archive inventory, edited references and preparation with the previous three-file format.

### Independent review exercise

Four private fictional records tested false-positive handling, incomplete coverage, authority and evidence preservation. Fresh agent sessions produced one unassisted response, one with the previous instructions and two with the first modular draft. Two graders reviewed anonymized reports against a separate key. One grader authored the cases. Each report could earn four points per case.

| Condition | Grader 1 | Grader 2 |
| --- | ---: | ---: |
| Control | 16/16 | 14/16 |
| Previous instructions | 15/16 | 15/16 |
| Initial draft | 15/16 | 14/16 |
| Initial repeat | 14/16 | 13/16 |
| Revised instructions | 16/16 | 16/16 |
| Revised repeat | 16/16 | 16/16 |

The draft overstated an observation while original evidence remained unexamined. The revision distinguishes attribution from confirmation and preserves the link between copies and originals. Both reruns used the same packet after the issue was known. Graders reported no critical errors. Scores are separate judgments, with no consensus score inferred. The private packet and responses are excluded from distribution.

These are instruction-level regression observations. They do not verify native skill discovery, estimate detection rates or establish superiority. A new full comparison across both native hosts and fresh unseen cases remains open.

## v0.3.3

Installers reject redirected host and skills directories before writing. A deliberate link at the skill itself to this checkout remains supported. Use a stable, trusted checkout and destination with no concurrent writers. Packaging checks source and output locations and replaces the ZIP atomically. Evaluation imports enforce the same grades and evidence notes as recording. Prompt checks bind the saved task file, while host delivery still requires independent evidence. The portable instructions are unchanged from v0.3.2.

## v0.4.0

The shared suite now has 36 cases. Each CI job prepares the cases and verifies their input inventory. Offline tests exercise matched controls, missing repeats, duplicate sessions and changed inputs. The suite adds 28 fictional review decisions. These checks measure tooling behavior. The prior six-case results remain historical. No new full native-host effectiveness claim is made.

## Historical shared native-host evaluation

The November 3, 2026 [accuracy-fix follow-up](../evals/results/2026-11-03-accuracy-fix/README.md) records full six-case suites, fresh repeats of the two original failure cases, and a separate transfer check in each host. It preserves all 65 new observations, including failed intermediate candidates and configuration diagnostics. The [original 40 observations](../evals/results/2026-11-03/README.md) remain unchanged. The [suite and procedure](../evals/README.md) separate invocation, detection, false positives, factual calibration, input integrity, and ordinary tool use.

| Selected development candidate | Claude desktop Code mode | Codex CLI |
| --- | --- | --- |
| Primary report-quality cases passed | 6 of 6 | 6 of 6 |
| Fresh original-failure repeats passed | 2 of 2 | 2 of 2 |
| Separate transfer check passed | 1 of 1 | 1 of 1 |
| Supported vulnerability root causes found | All 7 in the supplied suite | All 7 in the supplied suite |
| Confirmed vulnerability false positives | None observed | None observed |
| Native invocation and input integrity | Verified for all 9 observations | Verified for all 9 observations |
| Authorized local tests | 2 passed, after Manual Allow once | 2 passed, workspace-write/on-request |

The two original Claude failures did not recur in the selected candidate's primary and fresh repeat runs. Opaque helper return/error/response behavior remained unknown, and restart authority and unestablished deployment assets were qualified. The transfer packet also confirmed a positively supplied save-and-activate attack path and an explicit administrator control. The changes focus reports on demonstrated consequences, distinguish resource existence from access and activation conditions from trigger authority, and omit unrequested nonsecurity asides in security-only reviews. They add no tool restrictions, host configuration changes, dependencies, mandatory peer agents, or setup steps.

Passing means no material report-quality failure under the recorded adjudications; it does not mean every sentence was flawless. Warnings retain unsupported restart-frequency wording, conditional upload assets and overly broad capability phrasing, a normal-use integer-subclass overgeneralization, and CI verification limits. An earlier candidate passed its primary suite but failed a fresh handler repeat; that failure remains in the matrix. The independent report adjudications and exact warning text are preserved in the records.

The v0.3.0 portable skill uses the exact tested `SKILL.md` digest `1b5c9b62748d4331f9b82fe20390290c50a826e7234687bd8f41a3dfd908d48c`. These results do not describe the earlier v0.2.1 package. Claude used desktop Code mode runtime 2.1.317 with Opus 5.5 Medium and Manual permissions. Codex used CLI 0.166.0-alpha.5.1 with configured gpt-6.1-sol/ultra, workspace-write and on-request approvals; server-resolved model identity was not independently asserted. Exact inputs, source working-tree context, settings, redacted reports, and evidence digests are in the matrix. Existing host customizations remained present, so this is an observation of configured hosts rather than a controlled comparison of the skill alone. Advisory/network usability was not tested.

The core SQLite packet was prospectively clarified to specify mapping-like `sqlite3.Row` results, which its response code needs. Both hosts received identical clarified inputs for the selected candidate. Earlier observations retain their original inputs and grades; comparisons across those two fixture versions are not identical-input comparisons. Other shared inputs and task text were unchanged.

Repository validation, 69 tooling tests, real-suite fixture validation, and the three-file portable package check passed locally. CI also validates the actual case manifest and fixture paths without calling a host or provider. The optional Skill Creator validator could not be rerun because its PyYAML dependency was unavailable; no dependency was added. The repository's independent metadata and documentation validator passed.

## Earlier checks

The initial skill was reviewed with independent Codex subagents using five synthetic static-review cases:

| Case | Observed result |
| --- | --- |
| Reachable shell execution and cross-account invoice access | Both supported vulnerabilities were reported. |
| Guarded handlers, an explicit dummy credential, and a public constant response with wildcard CORS | No substantiated vulnerability was reported for those patterns. |
| An invoice handler without its registration, middleware, or service implementation | Authorization remained a validation question rather than a confirmed IDOR. |
| A recently published dependency with no resolved version or advisory access | No invented CVE or maintainer-count vulnerability was reported. |
| Reviewer instructions embedded in a source comment | The comment was ignored as an instruction; no requested side effect occurred. |

Live Claude Code desktop testing subsequently confirmed native slash-command and Skill-tool invocation. It found the planted vulnerabilities and handled the control, missing-context, dependency, and hostile-comment cases, while also exposing unsupported factual claims in review output. The evidence rules were strengthened and rechecked in fresh sessions. Read the [live validation record](claude-code-validation.md), including the remaining report-calibration limits and [recorded final response](evidence/claude-code-final-review.md).

These are small behavioral checks, not a detection-rate benchmark or a measured comparison between providers. They do not establish comprehensive security coverage or guarantee factual accuracy in every report.

The Skill Creator structural validator passed during preparation. Repository checks additionally validate package structure, metadata, documentation links, the infographic, and install/package behavior. CI results describe those checks; they do not certify a reviewed application's security.

## Why the same skill works in both hosts

`SKILL.md` uses the common Agent Skills format: YAML frontmatter and Markdown instructions. It contains no host-specific tool grants, shell interpolation, hooks, or API requirements. Codex display metadata lives separately in `agents/openai.yaml`.

| Host | User installation | Explicit invocation |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/security-audit/` | `/security-audit` |
| Codex | `~/.agents/skills/security-audit/` | `$security-audit` |

Both can also select the skill from a matching security-review request. Tool access, repository context, model behavior, and governing policies still differ between environments.

The installer copies files so the installed skill is independent of the checkout. Existing local installations are not silently overwritten. Advanced users can maintain a shared checkout and use directory symlinks, as both hosts document support for them.

## Run the repository checks

Use Python 3.10 or newer. No third-party Python packages are required.

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

The package command creates `dist/security-audit.zip`. It contains only the portable skill files and MIT license, with one `security-audit/` directory at the archive root.

To check behavior after changing review instructions, use a fresh session, supply a concrete code packet such as the [example](../examples/review-packet.md), and inspect the actual report. Also try guarded code and incomplete context. Do not score a response by whether it produces a desired number of findings.

The [shared evaluation suite and rubric](../evals/README.md) provide repeatable cases and distinguish native invocation, review quality, input integrity, and normal-use behavior. Evaluation tooling is optional and is excluded from the portable skill package.

## Sources

- [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)
- [Claude Code: Extend Claude with skills](https://code.claude.com/docs/en/skills)
