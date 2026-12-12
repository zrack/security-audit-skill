# Evidence recovery and decisions

Trace verified inputs, field precedence and the resulting persisted record separately. Look for early returns that preserve one field while discarding another. Compare a new record, a partially populated record, an identical repeat and a conflicting update. Preserve the difference between retaining one valid copy and losing the only copy.

When the requested scope includes evidence or workflow integrity, give each demonstrated loss of verified evidence or independently broken state transition its own heading under **Findings**. Name the lost evidence or broken transition in the heading. A downstream safeguard that still works limits the impact and belongs in the finding and its verification.

When fixing evidence recovery for an existing review, propose an evidence-only change that preserves the saved decision, local settings such as a baseline pin, and closure status. If closure requires an explicit local action, keep that action and its checks separate from repair, even when the import carries a verified closure. When a setting gates closure independently of evidence validity, test recovery with a matching and a conflicting setting. In both cases, verify that the evidence is restored, the decision and setting are preserved, and an open review stays open. Then verify that the explicit close succeeds only with the matching setting and the other closure checks satisfied.

When evidence and a decision have different owners, identify the contract for each. A signature can authenticate an observation without authorizing a local decision. If the contract explicitly delegates closure, test that delegation on its own terms. Avoid imposing local closure on unrelated systems.
