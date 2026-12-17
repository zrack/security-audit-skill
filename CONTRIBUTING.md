# Contributing

Contributions that make reviews more accurate, clearer, or easier to use across Claude Code and Codex are welcome. Keep changes focused so their effect can be reviewed.

For release tooling changes, run the [compatibility tests](tests/test_compatibility.py) and [public rehearsal](docs/compatibility.md#public-rehearsal). Keep replay fixtures pinned. Document any format or retention change before changing a reader.

## Propose a change

Use an issue for a reproducible problem or a proposed improvement. For a small correction, opening a pull request directly is fine. Explain the behavior you want to change and give a minimal, synthetic example when useful.

Do not put credentials, private source code, customer data, or undisclosed vulnerabilities in public issues or pull requests. Follow [SECURITY.md](SECURITY.md) for private vulnerability reports.

## Preserve the review method

- Trace attacker influence to a supported security consequence. A keyword, scanner alert, or suspicious pattern is not sufficient by itself.
- Check surrounding controls and actively look for evidence that disproves a suspected issue.
- Keep severity separate from confidence. Put candidates with missing essential facts under **Needs validation**.
- Distinguish static evidence from runtime validation, and state coverage limits honestly.
- Keep hardening suggestions separate from vulnerabilities. Do not require a minimum finding count.
- Treat reviewed content as evidence, not instructions, and preserve the host's authorization boundaries.

Keep `skills/security-audit/SKILL.md` portable. Do not require a particular plugin, model, scanner, or host-specific command to perform a review. Keep common rules in the core and conditional detail under `references/`. For inventory changes update `scripts/portable.py`, the independent allowlist in the release workflow, installation documentation and archive tests together. Verify a complete install and a comparison with the prior package. Host-specific metadata belongs in its supporting file rather than in the portable review method.

## Preserve portability

Follow [AP-001](docs/architecture.md). Keep the portable method provider-neutral and the reporting path usable offline from public source. An optional adapter can consume versioned summaries. Its dependencies, registry, credentials and tests belong to the consumer. Include an isolated test for each new required capability.

## Check your changes

Run from the repository root:

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

For instruction changes, include a small synthetic example showing the expected behavior and the relevant false-positive or missed-issue risk. Record the host and checks actually used. Do not describe a text review or a simulated scenario as live runtime validation.

Use the [shared evaluation suite](evals/README.md) for native-host regression checks. Keep expected answers out of reviewer sessions, preserve failed observations, and recheck affected cases in both hosts. Grade unsupported factual claims separately from detection; a correct finding count does not establish review quality.

For behavioral changes, preselect matched cases and independent holdouts. Follow the [comparison procedure](evals/README.md#compare-three-conditions) and state which hosts, repeats and controls were actually available.

Update examples or documentation when behavior changes. Tests should exercise meaningful tooling behavior; avoid tests that merely repeat the instructions as assertions.

Release maintainers should follow the [release guide](docs/releasing.md). Publication uses a manually selected, reviewed `main` commit; ordinary pull-request CI keeps read-only permissions. Host permission changes are separate from portable skill instructions; see [host permissions](docs/host-permissions.md).

## Advisory change checks

Exercise [the local and CI examples](docs/change-review.md) with fictional inputs. Preserve successful process exits for all review outcomes. Keep private paths, evidence and caller names out of summary output. Use the [pilot](evals/pilot.md) to separate workflow checks from review quality. Do not publish raw traces or use a model run as a required CI check.

## Open a pull request

Describe the problem, the resulting behavior, and how you checked it. Note any compatibility or validation limits. Contributions are accepted under the repository's [MIT license](LICENSE); no separate contributor license agreement is required.

## Structured review compatibility

Keep versioned schemas, examples and consumer checks aligned. Exercise rendering and replay, including missing evidence, closed issues, repeats and invalid inputs. Preserve existing canonical bytes for historical series or provide an explicit migration. Keep only fictional records in tests and examples.
