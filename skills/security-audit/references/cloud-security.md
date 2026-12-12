# Cloud and deployment controls

Separate resource existence from access to it. A directory write permission establishes a write capability, not an inventory of files or their owners. An unexamined deployment directory, service, or credential is not known to exist or to be absent; ground the finding in demonstrated targets and leave other targets conditional.

Keep activation mechanism separate from trigger authority. A changed setting taking effect on service startup, reload, or restart establishes when it becomes active; it does not establish who can trigger that event. When only the activation condition is supplied, a bounded conclusion is "takes effect on the next restart; trigger authority needs validation." Preserve an explicitly supplied activation path or permission when one exists.

| Area | Investigate | Avoid this false positive |
| --- | --- | --- |
| Configuration and generated defaults | Test backdoors, permissive defaults, disabled controls, debug exposure, CI permissions, deployment assumptions. | A comment or development fixture does not establish production exposure; inspect how it is used. |

For identity policies, separate declared roles from effective grants. Check the principal, resource, action, conditions and applicable denies. Account for inherited permissions and environment boundaries. A public route and anonymous access are different claims.

For data movement, trace destination region, replicas and retention against a supplied policy. Encryption may reduce exposure while leaving a residency requirement unmet. For missing audit events, distinguish a disabled collector from a delayed or filtered query. Identify the records and time range actually checked.
