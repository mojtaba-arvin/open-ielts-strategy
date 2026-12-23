# Legacy: local product CLI

> **Status: legacy / optional engineering.** This is not the primary product workflow and is not required to create, personalize, practice, or revise a Skill. The current supported entry point is the [Chat-first quick start](../quickstart.md).

The `ielts` command and related local Knowledge Pack tooling are retained for compatibility, research, and historical continuity. They require a local Python environment and, for model-backed operations, an explicitly configured provider. Do not direct a new learner to install this stack as the first step.

## When this legacy path is relevant

Use these commands only when intentionally working on the retained local knowledge-library or published Knowledge Pack implementation, and only after reviewing its security, rights, privacy, and operational constraints.

The old command guide is preserved below for maintainers. It does not imply that these components are part of the current Chat-first user journey, that a published Knowledge Pack exists, or that the system has production acceptance.

## Private source to reviewed knowledge

Keep transcripts, source bodies, extraction drafts, learner notes, and review metadata in the local SQLite database. They are not committed by these commands.

Import a transcript from a file or standard input:

```bash
ielts library ingest ./podcast-notes.txt \
  --title "Podcast: speaking fluency" \
  --type podcast_transcript \
  --language en \
  --rights-status personal_copy_unverified
```

The command prints a source ID. Then explicitly select a model to extract structured strategy candidates:

```bash
ielts extract --source-id src_ID --provider ollama --model qwen3:8b
```

For an explicitly selected HTTPS API provider, use `--provider openai-compatible` and configure its endpoint and environment-backed API key. There is no silent cloud fallback. Remote extraction sends selected source segments to that provider; use it only when that disclosure is permitted.

Inspect and curate drafts:

```bash
ielts library semantic-items src_ID
ielts library review-semantic sitem_ID --status user_approved \
  --note "Reviewed for my personal IELTS study"
```

Content approval and publication/rights approval are separate. A personal-study review does not authorize publication. A private-copy declaration, public URL, attribution, or model rewriting is not publication permission.

## Portable Knowledge Pack consumption

A consumer can use only a committed published pack; it does not need the original transcript, private SQLite database, or extraction provider.

```bash
ielts knowledge-status --pack ./knowledge
ielts study --pack ./knowledge --skill speaking
```

A missing or invalid pack is a blocker for pack-backed consumption, not a reason to create placeholder IELTS content. Do not claim a default approved Knowledge Pack exists unless one is actually present and validated.

## MCP and deployment

The optional MCP STDIO/Streamable HTTP server and Docker/Compose/Kubernetes/Nginx assets are legacy deployment surfaces. They are not required for ordinary ChatGPT use. Any external activation requires separate operator authorization, security review, and environment-specific evidence. A passing local test is not production acceptance.

## Trust boundaries

- All model-generated extraction records remain drafts until a human reviews them.
- Schema validity and source-span matching do not prove IELTS correctness.
- Public URLs, attribution, personal-copy status, and model rewriting do not grant publication rights.
- Keep private transcripts, SQLite data, backups, and reviewer notes outside Git.
- Synthetic tests do not establish learning gains, official band accuracy, or examiner equivalence.

See [folder disposition](../folder-disposition.md) for the retained/legacy status of the underlying code and documentation.