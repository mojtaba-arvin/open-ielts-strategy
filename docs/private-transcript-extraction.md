# Local private transcript extraction

These utilities are opt-in, local-only tools. They use a local Ollama endpoint
and write candidate material outside the public repository. They do not fetch
private source files, upload transcripts, create GitHub artifacts, or publish
extracted content.

## Single-transcript utility

scripts/private_transcript_extract.py accepts one transcript per invocation
through the local PRIVATE_TRANSCRIPT_1517 environment variable. It writes
one private candidate JSON file outside the repository.

~~~bash
PRIVATE_TRANSCRIPT_1517="$(cat /private/path/to/transcript.txt)" \
  python scripts/private_transcript_extract.py \
    --model qwen3:8b \
    --endpoint http://127.0.0.1:11434/api/generate \
    --output /private/path/to/candidates.json
~~~

Avoid exposing transcript contents through shell history, process inspection,
or terminal logs. Prefer a protected local environment file or another
short-lived secure mechanism for supplying the single-input value.

## Resumable batch utility

scripts/private_transcript_batch_extract.py processes pending records from
a local private source directory and a local private manifest. It performs no
GitHub or other remote source fetches.

First run a read-only integrity check. The dry run verifies manifest paths and
Git blob SHAs, reports aggregate counts only, and does not create the output
directory or initialize the model:

~~~bash
python scripts/private_transcript_batch_extract.py \
  --source-dir /private/path/to/private-source-root \
  --manifest /private/path/to/private-manifest.json \
  --output-dir /private/path/to/private-extraction-output \
  --model qwen3:8b \
  --endpoint http://127.0.0.1:11434/api/generate \
  --dry-run
~~~

Then process the pending corpus sequentially:

~~~bash
python scripts/private_transcript_batch_extract.py \
  --source-dir /private/path/to/private-source-root \
  --manifest /private/path/to/private-manifest.json \
  --output-dir /private/path/to/private-extraction-output \
  --model qwen3:8b \
  --endpoint http://127.0.0.1:11434/api/generate
~~~

Optional controls:

- Repeat --source-id with an exact stable ID from the private manifest to select
  specific records.
- Use --limit N to process at most N pending records in one run.
- Re-run the same command to resume. Completed outputs with the same source
  blob SHA are skipped; changed source bytes fail the SHA check rather than
  being silently treated as the same transcript.

The batch utility requires exactly one source path and one Git blob SHA per
manifest record. It preserves manifest-assigned IDs. Records with unresolved
episode identity must retain their YT- plus 11-character video ID; the
runner never guesses an episode number or upgrades an ambiguous record to a
TR-#### identifier.

## Private output and resumability

- Candidate files are named with the stable source ID and a short blob-SHA
  prefix. They contain extracted source spans and must remain private.
- The output directory is restricted to owner access; candidate files and
  progress.json are written with owner-only permissions.
- The progress file stores source IDs, blob SHAs, status, candidate counts,
  and safe error classes only. It never stores transcript text or filenames.
- Console output contains aggregate counts and safe error classes only.
- Existing candidate files are never overwritten.
- A candidate is always claim_eligible: false and
  publication_status: not_approved, including records whose identity still
  needs review.

Keep the source directory, manifest, output directory, and any local
environment files outside this repository. Do not upload candidate JSON,
progress files, raw transcripts, prompts, model output, or private metadata to
issues, pull requests, CI artifacts, or public storage.

## Review and publication boundary

The extraction model produces candidates, not verified IELTS guidance.
Automatic transcript accuracy remains unverified. Exact-span and blob-SHA
validation do not establish educational correctness, usefulness, or
publication rights. Generalize useful principles, write independent examples,
preserve only permitted stable source IDs, and complete human content and
publication review before any public integration.

The retired GitHub Actions transcript workflows are not a processing path.
The batch utility is local-only and does not modify the private manifest or the
public source registry.
