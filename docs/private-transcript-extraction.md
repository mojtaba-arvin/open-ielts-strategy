# Private transcript extraction (GitHub Actions + Ollama)

This workflow runs Ollama inside a GitHub-hosted Ubuntu runner. It does not
require Ollama on the user's computer and does not call a paid API or a remote
inference provider.

**First run:** after this workflow is merged to `main`, the `push` trigger
starts the first extraction automatically. It uses `PRIVATE_TRANSCRIPT_1517`
and `qwen3:8b`; no manual action is needed for the initial run. The trigger is
restricted to changes to this workflow file on `main`. Later manual reruns are
available through `workflow_dispatch`.

## Run once

1. Open **Actions → Private transcript Ollama extraction → Run workflow**.
2. Select branch **main**.
3. Keep `PRIVATE_TRANSCRIPT_1517` as the secret name (or enter another
   repository Actions Secret name that contains the transcript).
4. Keep `qwen3:8b` as the model (or enter another installed Ollama model ID).
5. Start the workflow and wait for the extraction job to finish.
6. Download the run artifact named
   `encrypted-private-transcript-candidates-<run-id>`.

The workflow input selects the secret by name; the secret value is never an
input parameter and is never printed. The initial automatic run uses the
existing `PRIVATE_TRANSCRIPT_1517` secret by default. The selected secret must exist in the
repository's Actions secrets and its value must fit GitHub's repository-secret
size limit.

## Artifact decryption and privacy

The repository is public, so treat Actions artifacts as publicly accessible.
The workflow encrypts candidate JSON with AES-256 before upload and keeps the
artifact for one day. To keep this first run to the one existing secret, the
SHA-256 digest of the complete selected transcript secret is used as the GPG
encryption passphrase (so multiline secrets are handled consistently).
Download the artifact and decrypt the `.gpg` file using the SHA-256 hex digest
of that exact secret value; do not paste the secret into logs, issues, pull
requests, or the repo.

**Security trade-off:** deriving the encryption passphrase from the transcript is
less robust than a separate high-entropy key, especially if the transcript is
short, predictable, or available elsewhere. This is a deliberate one-secret
mode for the requested initial run, not the preferred long-term key-management
design. The raw transcript is still processed on GitHub-hosted infrastructure;
do not run this workflow if that processing location is unacceptable.

The workflow writes the plaintext candidate file only to the ephemeral runner,
encrypts it before artifact upload, and removes the plaintext file. It uploads
only ciphertext and non-sensitive metadata/counts. The separate audit JSON
contains only transcript presence and aggregate character/word/line/paragraph
counts; it does not contain transcript text. Artifact retention is one
day; download and store any needed result securely before expiry.

## What extraction means

The output is a private authoring dataset, not model fine-tuning and not a
trained Agent Skill. It contains candidate notes with exact source offsets,
topic tags, rationales, and `needs_review` status. Exact-span validation only
confirms that an excerpt exists at the returned offsets; it does not establish
transcription accuracy, correctness, usefulness, or publication rights.

No candidate is automatically promoted or published. Automatic transcript
accuracy remains unverified. This extraction is not an IELTS score, skill-lift
measurement, or independent educational validation. It does not modify
`registry/sources.json` or grant redistribution permission. Third-party
excerpts must not be published without a separately established rights basis
and approval under [Issue #109](https://github.com/mojtaba-arvin/open-ielts-strategy/issues/109).

## Scope boundary

This change preserves the existing private local extraction utility and adds a
GitHub-hosted one-time execution path. It does not replace the repository's
existing goals or claim to implement the later portable Knowledge Pack,
model-selectable Q&A, study, example-generation, or practice experience.
