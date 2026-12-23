# Google Drive publishing and NotebookLM synchronization

## Purpose and boundary

Google Drive publishing is an **optional** path for users who want stable,
versioned files in a Drive folder before adding or refreshing those files in
Gemini Notebook (formerly NotebookLM).

The normal GitHub Pages and Release download path remains public and requires
no Google Drive permission. The Drive adapter is never loaded by the normal
release workflow and never asks for Drive access merely to download a Pack.

The personal Gemini Notebook API does not accept Google Drive URLs as sources
and does not expose a source-refresh operation. Therefore:

1. This adapter publishes supported binary files into a user-selected Drive
   folder and preserves their Drive file IDs.
2. The user adds those files to NotebookLM through its UI and refreshes the
   source when a new Pack version is available.
3. The adapter does not claim that NotebookLM ingestion, refresh, or Studio
   artifact regeneration happened automatically.

## Current implementation

Implementation: `scripts/notebooklm/drive_sync.py`.

- Uses Google Drive API v3 and the least-privilege
  `https://www.googleapis.com/auth/drive.file` OAuth scope.
- The caller supplies a folder ID selected and authorized by the user, normally
  through Google Picker. The adapter does not implement a Picker UI and does
  not scan the user's entire Drive.
- Supports NotebookLM-compatible binary files such as PDF, DOCX, PPTX, EPUB,
  RTF, Markdown, TXT, CSV, supported images, and audio files.
- Does not create native Google Docs documents in this first implementation.
- Uses multipart upload for files up to 5 MiB and resumable, chunked upload for
  larger files.
- Updates the same Drive file ID for a newer Pack version and records each
  previous `headRevisionId`, version, and digest in the private manifest.
- Relies on Drive's native revision history rather than pinning every revision
  forever. Google permits only 200 revisions per file to be kept forever, so
  automatic permanent pinning would eventually make updates fail.
- Does not delete files, trash files, or grant public/external sharing.
- Does not trigger NotebookLM source ingestion or refresh.

## Stable identity and private state

The stable source identity is:

`selected_folder_id + pack_id + source_id`

The adapter stores an app-private `openIeltsKey` in Drive `appProperties`,
together with Pack ID, source ID, Pack version, release tag, and SHA-256 digest.
The private local state store maps this identity to:

- Drive file ID and name
- Pack version and release tag
- SHA-256 and Drive MD5 checksums
- Drive head revision ID
- Previous head revision IDs, versions, digests, and sync timestamps
- Private `webViewLink`
- MIME type and last synchronization timestamp

The state file is written with owner-only permissions and contains no OAuth
access token, refresh token, client secret, or other credential. Drive's native
revision history remains subject to Google's retention policy; the adapter does
not pin every revision forever (Drive allows at most 200 permanently pinned
revisions per binary file). It must live
outside the repository and be backed up only through a private mechanism.

## Preview, apply, and conflict policy

`DriveSyncPublisher.preview_sync(...)` is read-only. It returns one action per
source:

| Action | Meaning |
|---|---|
| `create` | No app-managed file exists for this stable source ID |
| `update` | A new Pack version is available and the managed file has not been edited externally |
| `metadata_update` | Content is unchanged but the Pack version or release tag changed |
| `adopt` | A matching app-managed Drive file exists and can be safely recorded locally |
| `unchanged` | Remote content and version already match |
| `conflict` | External edit, same-version content drift, duplicate app key, or metadata mismatch |
| `stale` | The mapped file is missing, trashed, or moved out of the selected folder |
| `failed` | A local validation or remote read failed |

Applying a plan requires both `dry_run=False` and `authorized=True`.

Safety rules:

- A new Pack version updates the existing Drive file ID only when the remote
  MD5 still matches the last synchronized revision; the previous head revision
  ID is retained in the private manifest.
- A content change without a Pack version change is rejected.
- A manual Drive edit is detected and is never silently overwritten.
- A missing or trashed mapped file is marked stale; the adapter does not create
  a replacement automatically.
- If a local state mapping was lost, `bind_existing_file(...,
  verified_by_user=True, authorized=True)` requires the user to verify the
  remote file before adopting its ID.
- Ambiguous create/update failures are reconciled by querying the stable
  `appProperties` key. Non-idempotent writes are not blindly replayed.
- Partial failures are reported per source; successful sources are retained
  and a later run can continue safely.

## OAuth and account access

The adapter accepts a caller-provided OAuth token function. It does not launch
an OAuth consent screen or store credentials. The caller must configure the
`drive.file` scope and pass a folder ID the user has selected and authorized.
The adapter does not request the broad `drive` scope.

A 401/403 authorization failure is reported without exposing the token. Rate
limits are retried only when Google explicitly rejects the request; safe reads
and metadata-only updates use bounded exponential backoff. Ambiguous binary
uploads are reconciled rather than blindly repeated.

## Operational workflow

1. Download the version-pinned Pack or Edition from GitHub Releases (no Drive
   permission is required). Historical Releases may still be mutable at the GitHub
   layer. The repository-level immutable-release setting is enabled; verify the
   `immutable` field after every new Release is published.
2. Select a Drive folder through a user-consented Picker flow and provide its
   folder ID to the optional adapter.
3. Run a dry-run preview and inspect every proposed create/update/conflict.
4. After explicit user authorization, apply the sync.
5. Review the private manifest and per-source results.
6. In NotebookLM, add the Drive files as sources or refresh the existing
   sources. Confirm their processing state in the NotebookLM UI.

## Manual acceptance still required

The repository includes mocked transport tests for OAuth header handling,
multipart/resumable uploads, idempotency, stable file IDs, revision preservation,
manual-edit conflicts, stale-file handling, and partial failure recovery.

A live end-to-end test has not been performed because it requires a dedicated
personal Google test account, a user-selected Drive folder, and an authorized
`drive.file` OAuth grant. The test must confirm that a file updated in Drive
can be refreshed as a NotebookLM source and that the source reflects the new
content. This manual test is separate from the GitHub Release/Pages pipeline.

## Official references

- [Google Drive API v3 overview](https://developers.google.com/workspace/drive/api/guides/about-sdk)
- [Choose Google Drive API scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth)
- [Upload file data](https://developers.google.com/workspace/drive/api/guides/manage-uploads)
- [Search for files and folders](https://developers.google.com/workspace/drive/api/guides/search-files)
- [Custom file properties](https://developers.google.com/workspace/drive/api/guides/properties)
- [NotebookLM source support and Drive URL limitation](https://developers.google.com/notebook/docs/sources)
