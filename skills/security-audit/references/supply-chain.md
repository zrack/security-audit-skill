# Dependencies and release provenance

- Identify the exact resolved package, version, source/registry, and lockfile change. Inspect new install scripts, transitive changes, and the way the application uses the package.
- When advisory lookup is available and relevant, verify current claims against primary advisories or maintainer records. Cite the advisory and affected version range; distinguish a version match from proven application exploitability.
- Without current advisory evidence, say the advisory check was not performed. Do not invent CVEs, treat a clean scanner result as a guarantee, or call a package vulnerable solely because it is new or has few maintainers. Separate supply-chain concerns from confirmed vulnerabilities.

For CI changes, compare the exact event, checked-out revision, executable inputs, token permissions, secrets, caches and artifact consumers across the base and proposed versions. Distinguish untrusted change content from reviewed base code. Determine which jobs can publish and which can only build. Separate a requested permission from a grant available on the actual event.

For an artifact, compare the expected repository, immutable revision, workflow identity and digest with verified provenance. Record which checks actually ran. A checksum served alongside a download can confirm a byte match without establishing publisher identity. A valid signature says nothing about review quality.
