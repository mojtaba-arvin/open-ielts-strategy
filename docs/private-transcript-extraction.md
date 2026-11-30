# Private transcript extraction (local Ollama)

This opt-in local runner extracts candidate learning notes from a user-supplied
automatic transcript. It uses the repository's existing loopback-only Ollama
provider and exact-source-span validation. It does not use a paid API, remote
provider, or implicit fallback.

## Input and execution

A GitHub Actions repository secret is available only to a workflow that GitHub
runs; a local process cannot read or download that secret. To run locally, make
the original transcript available on your machine and pass it through the
environment variable without placing its contents in shell arguments:

```bash
export PRIVATE_TRANSCRIPT_1517="$(< /path/to/your/transcript.txt)"
python scripts/private_transcript_extract.py \
  --model qwen3:8b \
  --output "$HOME/.local/share/open-ielts/private-transcript-candidates.json"
unset PRIVATE_TRANSCRIPT_1517
```

Start Ollama locally first and ensure the selected model is already available.
The provider accepts only a loopback HTTP endpoint. The output path must be
outside the repository and must not already exist. The runner creates the
output file with mode 0600 and its parent directory with mode 0700 where
supported.

## Data handling

- Source processing uses an in-memory SQLite store; the raw transcript is not
  written to a database file by this runner.
- Candidate records are written only to the explicitly selected local output
  file. That file may contain exact source excerpts and must remain private.
- Console output contains only status, candidate count, output path, and the
  non-claimable status. Model/provider exceptions are replaced with a generic
  diagnostic so source text is not echoed.
- The model sees each segment only through the local loopback Ollama endpoint.
- Every candidate remains `needs_review`; exact-span validation proves only
  that an excerpt exists at the returned offsets, not that it is true, useful,
  correctly transcribed, or publishable.
- Automatic transcript accuracy remains unverified. Speaker attribution,
  omissions, and ASR errors may affect extracted candidates.
- Candidate extraction is not an IELTS score, skill-lift measurement, or
  independent educational validation.

## Publication boundary

The output is a private authoring aid, not a Knowledge Pack. Do not copy
third-party excerpts or derived material into a public pack unless the exact
rights basis and publication approval are independently established under
[Issue #109](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/109).
The extraction runner does not change `registry/sources.json` or grant
redistribution permission.
