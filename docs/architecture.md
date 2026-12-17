# Security Audit architecture

## AP-001 · Portability is a release requirement

**Decision · Accepted December 12, 2026.** A team must be able to install the review instructions, use its own compatible host, retain its evidence and render its reporting from the public distribution alone. Removing every integration must leave that workflow intact. The project maintainer's accounts, private repositories, network, storage and credentials must never be prerequisites.

Continuity Ledger is the **first integration customer**. It consumes the same documented summaries available to any other adopter. Its registry, GitHub origin check, storage layout and decision gates belong to that integration.

| Boundary | Responsibility | Dependency |
| --- | --- | --- |
| Portable skill | Scope, evidence, severity and reporting instructions | User-selected compatible host, model and authorized tools |
| Upgrade and recovery | Switch copied instructions separately from accepted evidence. Verify restored copies against a protected digest. | Trusted local source directories, private storage and Python |
| Advisory review | Compare declared revisions, validate evidence and flag omissions | Local files and standard-library Python. Local Git is optional. |
| History | Validate reviews, replay evidence, derive changes and export SARIF and summaries | Public source files, Python 3.10+ standard library, local disk |
| Dashboard | Render one or more verified histories as a self-contained HTML file | Same source files and a local browser |
| Integration | Map a summary to a consumer's project, access policy and decisions | Optional consumer-owned adapter |

![A scoped request and the installed instructions enter your chosen host. The host provides project access and returns a scoped report.](../assets/security-audit-architecture.svg)

## Data flow

```mermaid
flowchart TD
    R["Accepted review"] --> H["Verified private history"]
    H --> D["Offline dashboard"]
    H --> E["Private historical SARIF"]
    H --> C["Read-only comparison"]
    T["Candidate and trusted inputs"] --> C
    C --> P["Eligible preview and separately approved export"]
    H --> S["Versioned summary"]
    S --> L["Optional Continuity Ledger import"]
    S --> O["Other optional consumers"]
```

Use the [recheck guide](recheck.md) before sharing a replacement report. Private historical SARIF remains inside the archive.

## Change review boundary

```mermaid
flowchart TD
    G["Trusted local commits"] --> P["Private change packet"]
    F["Supplied snapshots"] --> P
    P --> C["Advisory comparison"]
    R["Head review"] --> C
    H["Accepted history and trusted digest"] --> C
    C --> L["Private details for the maintainer"]
    C --> S["Counts and reason codes for CI"]
```

The [change packet](../schemas/change-v1.schema.json) stays separate from history. The CLI verifies declared identity and an optional Git inventory. The reviewer establishes origin, impact and test evidence. Missing context stays incomplete. No arrow promotes a baseline, changes a gate or transfers data. The [pilot](../evals/pilot.md) has separate, private workspaces.

### Rules for changes

1. Keep host-specific metadata separate from the review method. A plain Markdown report must remain usable without the Python tools.
2. Keep local history and reporting independent of network services, provider SDKs, Git remotes, account registration, telemetry and license servers. Distribution, release verification and the user's chosen AI host may need connectivity. The host's own data handling remains subject to the user's configuration.
3. Keep the full review, evidence, changes and SARIF under the operator's control. Generating a report grants no authority to send it. Consumers pull only the minimum agreed contract through an explicitly configured handoff.
4. Publish contracts and examples alongside code. Use stable namespace/project labels without requiring a hosting provider. Preserve existing history replay. For incompatible changes introduce a new schema version, retain readers for existing records and document migration.
5. Keep provider credentials, retries and policy decisions inside adapters. Consumer failure may stop an import. It must never invalidate an otherwise valid local review or prevent reporting.

## Installation and history are separate

A host loads the copied instructions. A checkout supplies the optional tools. A third directory holds private records. Switching versions changes one host copy at a time. [Recovery](compatibility.md#restore-a-history) reads and verifies each record and creates a new copy. The operator decides when to select it. A consumer must never infer a new observation from a software rollback or a restored snapshot.

## Release checks

- [Run the public rehearsal](compatibility.md#public-rehearsal) with both host layouts. Verify the downloaded package independently of the release job.

- [Change review tests](../tests/test_advisory.py) compare the local and read-only CI examples and check a disposable Git rename. [Pilot tests](../tests/test_pilot.py) exercise masking, exclusions and disagreement with synthetic evidence.

- [Offline acceptance tests](../tests/test_dashboard.py) run the reporting pipeline in a fresh directory with only public files, standard-library Python, no Git metadata and a guard against network or subprocess calls. Browser checks exercise filtering at narrow and desktop widths.
- Run [the quickstart](standalone.md) with no adapters installed. Verify that modified or duplicate histories cannot produce a partial report. Confirm that sensitive evidence and source paths stay out of HTML.
- Run [the first consumer's contract check](integrations.md#consumer-acceptance) separately. A private consumer is never a required build or release dependency.

## Roadmap

See the [release roadmap](../ROADMAP.md) for milestones and decision criteria. The [December 2026 review](review-2026-12-16.md) covers the supporting evidence. Installing the skill enables no scheduled jobs, external services or integrations.
