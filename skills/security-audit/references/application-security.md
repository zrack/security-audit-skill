# Application and API controls

Follow one request from its entry point to the final operation. Compare an authorized case, a disallowed case and a missing-context case. Identify which guarantee each layer supplies.

| Area | Investigate | Avoid this false positive |
| --- | --- | --- |
| Secrets and data exposure | Embedded private credentials, sensitive logs/errors, client bundles, public artifacts, unsafe secret forwarding. | A public identifier, explicit dummy value, or placeholder is not automatically a live secret. |
| Authentication and authorization | Route and middleware coverage, object ownership, tenant boundaries, role escalation, session/token verification, privileged actions. | A handler may inherit authentication; authentication alone does not prove object authorization. |
| Injection | Attacker influence over shell commands, SQL/NoSQL queries, templates, expressions, deserialization, or executable code. | A subprocess or dynamic string alone is not injection. Examine argument handling, parameterization, and reachability. |
| Browser security | Output encoding, dangerous HTML contexts, cookie/session settings, CSRF defenses, OAuth redirects, credentialed cross-origin access. | Wildcard CORS alone is not proof of credential theft. Wildcard `Access-Control-Allow-Origin` blocks exposing a credentialed response; it does not determine whether a request sends cookies. Check the request mode, cookie policy, and exposed data. |
| Files and uploads | Path containment, symlinks, archive extraction, filenames, upload storage/execution, permissions, unsafe parsing. | Sanitizing a filename does not establish containment; a suspicious join is not enough without the actual resolved-path behavior. |
| Network boundaries | SSRF, redirects, internal/metadata endpoints, TLS verification, attacker-selected destinations and headers. | A server-side fetch is not SSRF without attacker control and a harmful reachable destination. |
| State and resources | Security-sensitive randomness/crypto, replay, race conditions, idempotency, money/privilege transitions, attacker-triggered resource exhaustion. | Missing limits need a supported abuse path and impact; local-only trusted tools have a different threat boundary. |

For privacy requirements, name the data class, recipient and applicable retention rule. Confirm the record actually reaches the destination or survives past the required deletion point. Masking in a view alone establishes only what the user sees.
