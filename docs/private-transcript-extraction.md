# Local private transcript extraction (single input)

This utility performs an opt-in extraction from one transcript supplied locally
through the `PRIVATE_TRANSCRIPT_1517` environment variable. It uses a local
Ollama endpoint and writes the candidate JSON outside the repository. It does
not upload the transcript, candidate text, or extraction artifact to GitHub.

## Scope

- One transcript per invocation; this utility is not a batch source-catalog
  processor.
- The model selects deterministic source-chunk IDs. Python maps those IDs to
  exact source spans and derives offsets.
- If the model repeats a valid chunk ID, the first occurrence is retained and
  later duplicates are ignored. Unknown IDs still fail closed.
- Candidates remain private, unreviewed drafts. Exact-span validation does not
  establish transcription accuracy, educational correctness, usefulness, or
  publication rights.
- The utility does not publish content or modify the public source registry.

## Run locally

Start Ollama locally and ensure the requested model is available. Provide the
transcript through the local process environment, then write the output to a
private path outside the repository:

```bash
PRIVATE_TRANSCRIPT_1517="$(cat /private/path/to/transcript.txt)" \
  python scripts/private_transcript_extract.py \
    --model qwen3:8b \
    --endpoint http://127.0.0.1:11434/api/generate \
    --output /private/path/to/candidates.json
```

Avoid shell history or process inspection exposure when handling sensitive
material; prefer a protected local environment file or a short-lived process
environment populated by a secure local mechanism. Keep both input and output
outside the repository and do not upload them to issues, pull requests, CI
artifacts, or public storage.

## Batch processing boundary

The local extraction command currently accepts one transcript per invocation.
It does not discover a private repository tree, paginate source files, maintain
a private manifest, or orchestrate resumable processing across a corpus. A
future batch runner must implement those capabilities explicitly and keep its
manifest and intermediate outputs outside the public repository. Do not treat
the retired single-input GitHub Actions workflows as a batch-processing path.

## Rights and publication

Automatic transcript accuracy remains unverified. Extracted candidates are
not verified IELTS guidance and are not eligible for automatic publication.
Generalize useful principles, write independent examples, preserve permitted
source attribution identifiers, and separately review educational validity
and publication rights before any public integration.
