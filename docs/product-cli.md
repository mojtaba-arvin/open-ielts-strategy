# Unified product CLI

The `ielts` command is the primary interface for both private knowledge authoring
and portable published learning. It delegates to the existing focused handlers;
it does not create a second storage format or bypass review and publication gates.

## Private source to reviewed knowledge

Keep transcripts, source bodies, extraction drafts, learner notes, and review
metadata in the local SQLite database. They are not committed by these commands.

Import a transcript from a file or standard input:

```bash
ielts library ingest ./podcast-notes.txt \
  --title "Podcast: speaking fluency" \
  --type podcast_transcript \
  --language en \
  --rights-status personal_copy_unverified
```

The command prints a source ID. Then explicitly select a model to extract
structured strategy candidates:

```bash
ielts extract --source-id src_ID --provider ollama --model qwen3:8b
```

For an explicitly selected HTTPS API provider, use `--provider openai-compatible`
and configure its endpoint and environment-backed API key. There is no silent
cloud fallback. Remote extraction sends the selected source segments to that
provider; use it only when that disclosure is permitted.

Inspect and curate the drafts:

```bash
ielts library semantic-items src_ID
ielts library review-semantic sitem_ID --status user_approved \
  --note "Reviewed for my personal IELTS study"
```

Content approval and publication/rights approval are separate. The
`user_approved` state above is sufficient for personal study; it does not
authorize publication. Do not run `review-publication --status approved` for
this `personal_copy_unverified` podcast source. Use `self_authored` only for
material you authored yourself, or `permission_confirmed` only when exact
publication permission is documented. A private-copy declaration, public URL,
attribution, or model rewriting is not publication permission.

After all required reviews, create a candidate Knowledge Pack, inspect its
diff, and use the signed release workflow:

```bash
ielts knowledge-publish --strategy ./private/strategy.json \
  --destination ./.local/candidate-knowledge --version 1.0.0 \
  --confirm-human-review
ielts knowledge-diff --current ./knowledge \
  --candidate ./.local/candidate-knowledge
```

The signed release command has separate approval and push steps documented in
[Knowledge Pack release authorization](release/knowledge-pack-release.md).
It pushes only to a non-default release branch and never merges or bypasses
branch protection. Keep the raw transcript and private database outside Git.
After every semantic item has been reviewed, raw source text can be irreversibly
purged locally with `ielts library purge-source-text src_ID --confirm`; old
backups remain separate copies.

## Import a connected-agent draft

A repository-connected agent can curate text supplied in chat and return a
strict strategy-content JSON handoff. It cannot access the ignored local
workspace or GitHub Actions Secret values. Save its JSON output locally under
`.local/`, then attach it to the private SQLite source record after reviewing
the relevant local semantic items:

```bash
ielts knowledge-import-draft \
  --source-id src_ID \
  --source-item-id sitem_ID \
  --strategy-json .local/agent-strategy-handoff.json \
  --strategy-id speaking.answer-development \
  --skill speaking \
  --provider-label chatgpt-connected-agent \
  --model-label selected-model
```

Repeat `--source-item-id` for each selected, locally reviewed semantic item.
The importer validates the strategy schema, rejects long verbatim source
passages, records private provenance mappings, and writes a mode-0600 draft.
It never marks content approved or publication approved. The generated JSON
must contain only the strategy fields documented in
[Agent-assisted knowledge curation](agent-knowledge-curation.md); do not add
source text, source IDs, offsets, or approval claims. A human must inspect the
evidence mapping and review the draft before promotion. This is a user-mediated
handoff, not direct remote access to the local workspace.

## Consume the portable Knowledge Pack

A cloned checkout can use only the committed published pack; it does not need
the original transcript, private SQLite database, or extraction provider.

```bash
ielts knowledge-status --pack ./knowledge
ielts practice "How can I develop a clear speaking answer?" \
  --pack ./knowledge --provider ollama --model qwen3:8b
ielts study --pack ./knowledge --skill speaking
ielts mentor --pack ./knowledge --strategy-id speaking.answer-development \
  --provider ollama --model qwen3:8b
ielts example --pack ./knowledge --strategy-id speaking.answer-development \
  --task "Demonstrate how to develop a clear, relevant Speaking response" \
  --provider ollama --model qwen3:8b
```

Use `ielts study --skill speaking` first to browse the published learning paths
without asking a question. Choose a strategy from the pack, then use `ielts
mentor` to get its rationale, application steps, and limitations. The `ielts
example` command asks the selected model for a fresh, original worked example
grounded in that published strategy; it is model-generated, not an authentic
IELTS question or candidate response. Both model-backed commands support an
explicitly selected local Ollama model or an explicitly configured
OpenAI-compatible provider. They require a valid published pack; they do not
generate repository-backed advice when no matching pack evidence exists.

The local private-library answer command is also available as
`ielts knowledge-answer`, but it reads the local SQLite library rather than the
portable published pack. Published Practice and Mentor responses cite the
versioned strategy evidence they use.

## MCP

`ielts mcp --pack ./knowledge` starts the published read-only stdio MCP server.
The optional Streamable HTTP server is a separate deployment interface and
retains its authentication, Host/Origin, rate-limit, audit, and operator
acceptance requirements. MCP does not expose private source transcripts by
default.

## Command groups

- `ielts library`: private local ingestion, search, source inspection, card and
  semantic review, relationships, publication review, deletion, and source purge.
- `ielts extract`: explicit local Ollama or explicitly configured HTTPS
  OpenAI-compatible semantic extraction.
- `ielts knowledge-publish`, `knowledge-diff`, and `knowledge-release`:
  candidate construction, review diff, and separately authorized release.
- `ielts practice`, `study`, `mentor`, and `mcp`: portable published-pack
  consumption.
- `ielts knowledge-answer`: optional local answer generation from reviewed
  private-library evidence.

All model-generated extraction records remain drafts until a human reviews
them. A valid schema or exact source span is not proof of IELTS correctness.

## Private backup lifecycle

The private SQLite library can be backed up and recovered with a local, provider-neutral
workflow. Keep backup files outside the repository on separately approved encrypted,
access-controlled storage; the backup helper itself does not encrypt them.

```bash
ielts knowledge-backup create --source .local/knowledge.sqlite3 \
  --destination /secure/private-backups/knowledge-2026-11-30.sqlite3
ielts knowledge-backup list --directory /secure/private-backups
ielts knowledge-backup restore \
  --backup /secure/private-backups/knowledge-2026-11-30.sqlite3 \
  --destination /secure/private-restore/knowledge.sqlite3
ielts knowledge-backup prune --directory /secure/private-backups --keep-last 5 \\
  --active-database .local/knowledge.sqlite3
```

The inventory verifies SQLite integrity and, when present, the sidecar manifest's size
and SHA-256. Legacy backups without manifests are labelled `legacy`; invalid manifests
block restore. Retention prints a dry-run plan by default. Review it and add `--apply`
only when ready to delete eligible older backups. Pass `--active-database` to protect
the live database. See [Private Knowledge Library Backup and Recovery](knowledge-backup-recovery.md)
for security limits and operator procedures.
