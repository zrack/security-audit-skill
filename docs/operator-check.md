# Independent operator check

**Can a new operator install and recover Security Audit using public instructions alone?** This check covers v1.0.0. A person who did not build the release should run it from a clean environment. Record the first point of confusion, even if you solve it yourself.

## Before you start

Use a temporary directory, a current GitHub CLI for release verification, Git, and Python 3.10 or newer. You can complete the file checks without Claude Code or Codex. For the separate discovery check, choose an installed host with a clean profile. Use only the public example. Keep private repositories, host traces and production histories out of this exercise.

| Step | What to do | What to record |
| --- | --- | --- |
| Verify | [Verify the release and the signed ZIP](https://github.com/zrack/security-audit-skill/blob/v1.0.0/docs/releasing.md#1-download-and-verify). Compare the tag and signer with the [reviewed commit](https://github.com/zrack/security-audit-skill/commit/13cb5762b18ee40a90a40addb5421cfde04eb5b0). | Verification result or the first failed check |
| Rehearse | Follow the [public rehearsal](https://github.com/zrack/security-audit-skill/blob/v1.0.0/docs/compatibility.md#public-rehearsal) using the downloaded ZIP and both tagged sources. | The command's JSON receipt and whether you needed help |
| Discover | If you have a compatible host, use the [project installation instructions](https://github.com/zrack/security-audit-skill/blob/v1.0.0/README.md#optional-install-for-one-project) in a disposable project. Copy the public `examples/review-packet.md` into it. Open a fresh session and request a static review of that file. | Host version and evidence that the host loaded the project skill. Record `unavailable` or `unverified` if appropriate. |
| Return | Use the form below. Keep the original receipt. Share only the reviewed form and the redacted receipt with the coordinator. | The outcome of the first attempt and any separately labeled retry |

Stop if the signer, source or ZIP does not match. Do not change trust settings or substitute a different digest to pass the check. If the current guide is unclear, record the step before seeking help.

## Return form

| Field | Your observation |
| --- | --- |
| Operator alias and date | |
| Independent of release implementation? | |
| OS and Python version | |
| Release tag and full source commit | |
| Release, asset and signer verification | |
| File rehearsal result and receipt | |
| Host, version and discovery evidence | |
| First confusing or failed step | |
| Help received, including any maintainer intervention | |
| Result after retry, if any | |

## How the coordinator evaluates the result

Compare all seven checks, both host layouts and both full digests with the [validation record](validation.md#public-download-check). Confirm the operator used public materials independently. Record a failed or assisted first attempt even if a retry works. A missing host check leaves discovery open. An automated receipt alone cannot show that a person understood the guide. Keep this decision separate from the [blind review pilot](../evals/pilot.md).
