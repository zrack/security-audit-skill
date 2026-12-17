# Security policy

This repository contains an instruction-only security-review skill and its bundled Markdown references, installation, validation, reporting and packaging tools. It is not an audit service. Reports should concern a security issue in this repository, such as unsafe installer behavior or instructions that cause a supported trust-boundary failure.

Treat [history snapshots](docs/compatibility.md#retention-and-access) as private evidence. Keep the latest accepted digest under separate access control. Pause writers before switching copies or recovering records. Use trusted local directories outside shared or untrusted worktrees.

## Report privately

Use [GitHub private vulnerability reporting](https://github.com/zrack/security-audit-skill/security/advisories/new). Do not disclose an unresolved vulnerability, credentials, or sensitive evidence in a public issue or pull request.

Include the affected revision, relevant host or environment, a minimal reproduction or evidence path, the supported impact, and any important prerequisites. Use synthetic data and redact secrets. A live exploit is not required when the evidence establishes the issue.

Vulnerabilities found in another project while using this skill belong with that project's maintainers and disclosure process. Do not send private findings from that project here.

## Scope and updates

Security fixes are made against the current default branch. There is no separate long-term support policy for older copies. Installed skills are local copies unless you deliberately link them to a checkout; review and apply updates when appropriate.

Review requests do not authorize testing discovered credentials, probing live systems, or publishing private findings. Keep any reproduction within the authorization you already have.

## Review artifacts

Treat all reports and history as private. Only use redacted inputs. Schema validation cannot identify secrets or authenticate findings. Keep private archives outside repositories. Do not publish SARIF, upload traces, or share compact summaries without authorization. Keep independent backups of the trusted review digest.
