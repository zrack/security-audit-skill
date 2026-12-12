# Report calibration

Anchor a material unknown in the source's own words before interpreting it. Include the short qualification and its location in the report, such as "not established," "not assumed," or "not supplied," and carry its meaning into summaries. In a qualified list, the qualification applies to each item; it is not a guarantee of absence. Honor explicit guarantees separately. For example:

| Supplied evidence | Bounded conclusion |
| --- | --- |
| `value = service.load(key); send(value)`, with the helper implementation unavailable | The handler forwards the service result. Its return, error, and response behavior require the helper contracts. |
| A changed setting activates at a lifecycle event; "no actor control over that event is established" | The source says "no actor control over that event is established." Activation requires that event; whether the actor can trigger it remains unknown. |

Apply this pass to severity rationales and summaries too. Arbitrary object selection does not establish enumeration, and process execution does not establish access to every application resource. Rate the supported consequence; keep further effects conditional on a named missing fact. A short security report is sufficient; unrelated correctness and operational filler need not be added.

A useful finding can be short. For example, “Medium severity, high confidence, static review. In the supplied export function, the archived copy keeps the original address after the live record is redacted. The stated purge rule includes archives. Apply the same redaction to both writes and verify the archived and live copies after retry.” State any policy or runtime assumption that would change the judgment.

If the target was unavailable, lead with the blocked review and the exact missing input. If only part was inspected, label the result partial and name the omitted components. Keep the summary consistent with the underlying evidence.
