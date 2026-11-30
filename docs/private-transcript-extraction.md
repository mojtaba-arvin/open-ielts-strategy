# Private transcript extraction (GitHub Actions + Ollama)

This opt-in workflow runs Ollama **inside a GitHub-hosted Ubuntu runner**. It
does not depend on Ollama installed on the user's computer and does not call a
paid API or a remote inference provider.

## Run

1. Configure the repository Actions secret named `PRIVATE_TRANSCRIPT_1517`.
   The value must be the user-provided automatic transcript and fit GitHub's
   repository-secret size limit.
2. Open **Actions → Private transcript Ollama extraction → Run workflow**.
   Run it from `main` only.
3. The job validates transcript metadata, installs Ollama on the ephemeral
   GitHub-hosted runner, downloads `qwen3:8b`, and runs
   `scripts/private_transcript_extract.py` against the secret.
4. On success, download the run artifact named
   `private-transcript-candidates-<run-id>`.

The workflow has a 120-minute timeout because model download and CPU inference
can be slow on a hosted runner. The model is downloaded for that run; it is not
persisted as a runner service or cache.

## Artifact privacy

The candidates JSON contains exact transcript excerpts, so treat it as
sensitive. It is not committed to the repository and is retained as a GitHub
Actions artifact for one day. Repository users who have permission to access
Actions artifacts may be able to download it. Do not run this workflow if the
transcript must not be processed or stored by GitHub. The raw transcript is
passed only as an environment variable to the audit and extraction steps; it
is never printed by these scripts. The Ollama server is bound to loopback on
the ephemeral runner.

## What extraction means

The artifact is a structured private authoring dataset, not model fine-tuning
and not a trained Skill. It contains candidate concepts/notes with exact
source offsets, topic tags, rationales, and `needs_review` status. Exact-span
validation confirms only that the quoted text exists at the returned offsets;
it does not establish transcription accuracy, correctness, usefulness, or
publication rights.

The next product step is to review candidates, convert approved material into
versioned Knowledge Pack entries, and connect those entries to the existing
retrieval-based IELTS answer and practice workflows. That produces a reusable
knowledge-backed learning capability without changing model weights. No
candidate is automatically promoted or published by this workflow.

Automatic transcript accuracy remains unverified. This extraction is not an
IELTS score, skill-lift measurement, or independent educational validation.
It does not modify `registry/sources.json` or grant redistribution permission.
Third-party excerpts must not be published without a separately established
rights basis and approval under [Issue #109](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/109).
