"""Portable inventory shared by packaging, installation, validation and evaluations."""

BASE_FILES = ("SKILL.md", "agents/openai.yaml", "LICENSE")
REFERENCES = (
    "references/application-security.md",
    "references/cloud-security.md",
    "references/supply-chain.md",
    "references/agent-security.md",
    "references/evidence-integrity.md",
    "references/test-integrity.md",
    "references/reporting.md",
)
PORTABLE_FILES = BASE_FILES + REFERENCES
