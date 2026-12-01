# Private transcript extraction (GitHub Actions + Ollama)

This workflow runs Ollama inside a GitHub-hosted Ubuntu runner. It does not
require Ollama on the user's computer and does not call a paid API or a remote
inference provider.

**First run:** before merging the workflow, configure both repository Actions
Secrets: `PRIVATE_TRANSCRIPT_1517` (the transcript) and
`PRIVATE_TRANSCRIPT_ARTIFACT_KEY` (a separately generated random 256-bit key;
see the encryption section below). After both exist, merging the workflow to
`main` starts the first extraction automatically with `qwen3:8b`. The workflow
fails in preflight before model installation if the independent key is absent
or malformed. The trigger is restricted to changes to this workflow and the
extraction scripts on `main`. Later manual reruns are available through
`workflow_dispatch`.

## Run once

1. Open **Actions → Private transcript Ollama extraction → Run workflow**.
2. Select branch **main**.
3. Keep `PRIVATE_TRANSCRIPT_1517` as the secret name (or enter another
   repository Actions Secret name that contains the transcript).
4. Keep `qwen3:8b` as the model (or enter another installed Ollama model ID).
5. Start the workflow and wait for the extraction job to finish.
6. Download the run artifact named
   `encrypted-private-transcript-candidates-<run-id>`.

The workflow inputs select both secrets by name; neither secret value is an
input parameter and neither value is printed. The initial automatic run uses
the existing `PRIVATE_TRANSCRIPT_1517` secret and the independent
`PRIVATE_TRANSCRIPT_ARTIFACT_KEY` secret by default. Both must exist in the
repository's Actions secrets; the transcript must fit GitHub's repository-secret
size limit.

## Artifact decryption and privacy

The repository is public, so treat Actions artifacts as publicly accessible.
The workflow encrypts candidate JSON with AES-256 before upload and keeps the
artifact for one day. It requires a separate, independently generated 256-bit
artifact key; the transcript is never used to derive or substitute for this key.

Before the first run, create the independent key directly in GitHub Actions
Secrets without displaying it in the terminal:

```bash
openssl rand -hex 32 | gh secret set PRIVATE_TRANSCRIPT_ARTIFACT_KEY --repo mojtaba-arvin/open-ielts-strategy
```

The value must be exactly 64 lowercase hexadecimal characters. The workflow
validates that the secret exists and has this shape before installing Ollama
or downloading a model. It fails closed if the key is absent or malformed;
there is no transcript-derived, hardcoded, or weak fallback. The workflow
input `artifact_key_secret_name` can select another repository Actions Secret
with the same format.

Download and unzip the artifact first. Decrypt the `.gpg` file locally
without placing the key in shell history or the process argument list:

```bash
read -rsp "Artifact key: " ARTIFACT_KEY
printf '\n'
printf '%s' "$ARTIFACT_KEY" | gpg --batch --quiet --pinentry-mode loopback \
  --passphrase-fd 0 --decrypt private-transcript-candidates.json.gpg \
  > private-transcript-candidates.json
unset ARTIFACT_KEY
```

Do not paste the key into logs, issues, pull requests, or the repository. Keep
the key in a password manager or other owner-controlled secret store. The artifact includes only ciphertext and
allowlisted aggregate metadata; no plaintext candidate text is uploaded.
The transcript and candidate JSON exist in plaintext only on the ephemeral
runner during processing and are removed after encryption where applicable.

The one-day artifact retention and public artifact visibility are deliberate
trade-offs. If this handoff is not acceptable, use the local private extraction
workflow instead and do not enable artifact upload.

## What extraction means

The output is a private authoring dataset, not model fine-tuning and not a
trained Agent Skill. It contains candidate notes with exact source offsets,
topic tags, rationales, and `needs_review` status.

The Ollama adapter asks the model to select deterministic source-chunk IDs,
not to reproduce private quotations or calculate offsets. Python maps each
selected ID back to the original source slice and derives character offsets;
unknown IDs are rejected; if the model repeats a valid chunk ID, the first occurrence is retained and later duplicates are ignored deterministically. This keeps provenance checks exact
without relying on small-model quotation copying. The selected chunks are
still unreviewed candidates, not verified educational content. Exact-span validation only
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
