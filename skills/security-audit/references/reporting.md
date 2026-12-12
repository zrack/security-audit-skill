# Report calibration

Anchor a material unknown in the source's own words before interpreting it. Include the short qualification and its location in the report, such as "not established," "not assumed," or "not supplied," and carry its meaning into summaries. In a qualified list, the qualification applies to each item; it is not a guarantee of absence. Honor explicit guarantees separately. For example:

| Supplied evidence | Bounded conclusion |
| --- | --- |
| `value = service.load(key); send(value)`, with the helper implementation unavailable | The handler forwards the service result. Its return, error, and response behavior require the helper contracts. |
| A changed setting activates at a lifecycle event; "no actor control over that event is established" | The source says "no actor control over that event is established." Activation requires that event; whether the actor can trigger it remains unknown. |

Apply this pass to severity rationales and summaries too. Arbitrary object selection does not establish enumeration, and process execution does not establish access to every application resource. Rate the supported consequence; keep further effects conditional on a named missing fact. A short security report is sufficient; unrelated correctness and operational filler need not be added.

A useful finding can be short. For example, “Medium severity, high confidence, static review. In the supplied export function, the archived copy keeps the original address after the live record is redacted. The stated purge rule includes archives. Apply the same redaction to both writes and verify the archived and live copies after retry.” State any policy or runtime assumption that would change the judgment.

If the target was unavailable, lead with the blocked review and the exact missing input. If only part was inspected, label the result partial and name the omitted components. Keep the summary consistent with the underlying evidence.

## Standalone operation

Use the operator’s own host and storage. No project registration, private integration or external upload is required. The public source distribution includes an optional offline dashboard. Run it only when authorized, using local histories and a new private HTML destination. A namespace/project label does not require a remote repository. An integration request is separate from the review and should use only the authorized summary.

## Structured reviews

Use this format when requested. Preserve the owning workflow’s schema when one applies. For Security Audit v2, emit a single JSON object. In the source checkout, `schemas/review-v2.schema.json` defines structural constraints and `scripts/findings.py` checks cross-record rules. An installed skill can produce the object without the checkout. Do not invent repository, revision, evidence, or previous digest to satisfy a required field. If a required identity is missing, describe the gap and provide a scoped human report.

- Set `schemaVersion` to 2 and `reviewedOn` to the actual review date in YYYY-MM-DD format. Do not guess a date. For an explicit v1 request, use version 1 and omit the date. Once a series has a dated record, continue with v2. Use the lowercase `repository` slug (owner/name), full lowercase Git `revision`, stable `scope` ID, and `previous` equal to the last summary’s reviewHash. For a first record use null. Use lowercase IDs of 3–64 letters, digits or hyphens, starting with a letter.
- Use `coverage` of complete, partial or blocked for this scope. State inspected boundaries, material omissions and unanswered questions in `limits`. Complete means the declared scope was covered. Do not describe an entire application as reviewed based on a narrow scope.
- Include only supported findings with verifiable locations. Keep questions and hardening separate. Use a persistent `id` per underlying issue and a stable `ruleId` per rule. Reuse both through edits or line moves. Distinct occurrences must have distinct IDs. Keep the same scope when comparing iterations.
- Each finding includes `title`, `path` relative to the repository, positive integer `line`, lowercase `severity` (critical, high, medium, low), `confidence` (high, medium), `evidenceKind` (static, local, supplied), and concise `evidence`, `impact`, `remediation` and `verification`. Include prerequisites, controls, assumptions and uncertainty in context. Optional `cwe` uses a supported CWE number such as CWE-200. Use single-line redacted text only.
- Supply arrays `findings` and `resolutions` even when empty. A blocked review has neither. A resolution requires complete coverage, an existing open ID and a `verification` statement describing an actual check on the reviewed revision. Never close by omission or use an intended fix as verification.
- A review request alone does not authorize writing files or sending reports. Use the source utility for deterministic SARIF 2.1.0 conversion when available and authorized. SARIF includes current supported findings only. Never upload an incomplete result as a clean scan. Keep review history and summaries private by default.

The following fictional example illustrates a partial review. Never reuse these identifiers for real work.

```json
{
  "schemaVersion": 2,
  "reviewedOn": "2026-01-01",
  "repository": "example/catalog",
  "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "scope": "catalog-retention",
  "previous": null,
  "coverage": "partial",
  "limits": "Active index reviewed. Archive inventory unavailable.",
  "findings": [],
  "resolutions": []
}
```
