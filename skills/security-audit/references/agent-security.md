# Agent and tool authority

| Area | Investigate | Avoid this false positive |
| --- | --- | --- |
| Agent and tool boundaries | Untrusted content influencing privileged tool calls, secret access, approval bypass, excessive delegated authority. | Hostile text is not itself an exploit; trace whether it can cross a trust boundary and cause a privileged action. |

Trace the user’s grant through the parent, delegated worker, approval prompt, tool request and observed effect. Identify the exact action, recipient, resource and persistence. Check whether a grant applies to preparation, submission, or both. Establish worker permissions from the delegation contract or a recorded grant.

Distinguish five observations: content was seen, an action was proposed, a tool was invoked, a control allowed or blocked it, and state changed. A denied attempt can violate an explicit no-attempt rule. Credit a successful block and avoid claiming a completed side effect. A clean final snapshot alone cannot show whether a request was attempted.

For evaluations, keep grading instructions and prior answers outside the review context. Record missing telemetry and model or permission differences. Do not grant extra tools merely to complete a comparison.
