# NotebookLM Google Drive Sync Architecture

- Issue: #597.
- Status: architecture decision; no OAuth integration is enabled.
- Research baseline: 2026-12-21.
- Related: publisher contract, API capability matrix, release engineering.

## 1. Product decision

Google Drive synchronization is an optional convenience layer for learners who want a long-lived NotebookLM Notebook to receive source updates.

It is not the default publishing channel and is not required to use the public Edition. The default remains:

GitHub Release ZIP/PDF/Markdown → learner-managed NotebookLM import.

The Drive path is:

Approved Pack sources → user-authorized Drive Publisher → stable Google Docs files → learner adds those Docs as NotebookLM sources → NotebookLM refreshes the Drive-backed sources.

This is distinct from the personal NotebookLM API. The personal API contract reviewed does not currently support adding Drive URLs directly. Do not describe Drive publishing as NotebookLM API ingestion.

## 2. NotebookLM Drive behavior

Google's NotebookLM Help describes importing Google Drive files as sources and refreshing Drive-backed sources when the original file changes. The Help documentation describes automatic refresh behavior, including periodic refresh and refresh when opening a Notebook.

Important boundaries:
- The user must add the Drive document as a source in NotebookLM.
- A GitHub change does not update a manually uploaded file.
- A Drive Publisher must update the same Drive document/file identity; creating a new file each time produces duplicate sources rather than an update.
- Studio artifacts are independent generated outputs and do not automatically regenerate when their source changes.
- Drive sync behavior, supported formats, and refresh timing can change; recheck official Help before every release.

Official references:
- NotebookLM Help Center: https://support.google.com/notebooklm/
- Add sources and supported source types: https://support.google.com/notebooklm/answer/16215270
- Google Workspace Drive sync announcement: https://workspace.google.com/blog/product-announcements/notebooklm-google-drive-sync

## 3. User experience

The Drive flow must be opt-in and explicit:

1. User selects a Pack and its version on GitHub Pages.
2. User chooses Connect Google Drive.
3. The application explains the exact data written, folder location, scopes, retention, and revocation behavior before OAuth consent.
4. The user authorizes the Drive Publisher.
5. The Publisher creates a dedicated app-managed folder and one Google Doc per selected source.
6. The user opens NotebookLM and adds the created Google Docs as sources.
7. Future approved Pack updates update those same Docs.
8. The user sees the last successful sync, pending changes, conflicts, and unsupported operations.

The UI must offer a clear disconnect action and explain that disconnecting OAuth stops future updates but does not delete the user's Drive documents or remove NotebookLM sources.

## 4. Drive ownership and file identity

The Drive Publisher must create a dedicated folder such as:

Open IELTS Strategy/
  NotebookLM/
    writing/
      00-start-here
      01-learning-map
      WRT-001-prompt-analysis
      ...

Rules:
- Only create and modify files owned by the integration or explicitly selected by the user.
- Never scan, index, or modify the user's entire Drive.
- Never overwrite an existing user document with a matching title.
- Store the Drive file ID for every managed source.
- Update the existing file ID for compatible source changes.
- Do not create a new Doc on every sync.
- Do not rename or delete user-owned files.
- If a managed file has been manually edited, detect the conflict and ask the user before overwriting.
- Keep a human-readable Pack version and source ID in each document title or header.

The file ID mapping is private user state. It must not be written to public GitHub manifests, release assets, Issues, Pages, or CI logs.

## 5. Private sync manifest

The user's private sync state should record:

| Field | Purpose |
|---|---|
| account_binding | Non-public reference to the authorized Google account |
| edition_id / pack_id | Stable product identity |
| pack_version | Version last synchronized |
| source_id | Stable source identity |
| source_sha256 | Exact GitHub source content hash |
| drive_file_id | Stable Google Drive file ID |
| drive_revision_id | Last observed Drive revision, when available |
| last_synced_at | Timezone-aware sync timestamp |
| sync_status | synced, pending, stale, conflict, needs_auth, blocked, or removed |
| last_error_code | Safe machine-readable error |
| last_error_summary | Redacted explanation |

Do not include OAuth tokens or refresh tokens in this manifest. Credentials belong in the platform's secure credential store.

## 6. Update algorithm

For each source in a new Pack release:

1. Verify the GitHub Release manifest and SHA-256 checksums.
2. Verify publication rights and content status before syncing.
3. Load the private mapping for the user's Pack.
4. Compare the new source digest with the last synchronized digest.
5. If unchanged, do nothing.
6. If no Drive file ID exists, create a new Google Doc in the app-managed folder and store the returned file ID.
7. If a Drive file ID exists, inspect the current managed document and revision state.
8. If no user-side conflict is detected, update the same document while preserving its file ID.
9. If a conflict is detected, stop and ask the user to resolve it; never silently overwrite.
10. Store the new source digest, revision ID, version, and sync timestamp.
11. Report per-source results and any partial failures.

The sync must be resumable and idempotent. A retry must not create duplicate Docs for sources that were already created successfully.

## 7. Deletions and source retirement

A source removed from a Pack must not cause automatic deletion of the user's Google Doc or NotebookLM source.

Instead:
- mark the source as retired in the next Pack release;
- display a retirement warning;
- preserve the Drive document by default;
- offer an explicit user-controlled deletion action only after the Drive API permissions and deletion behavior are reviewed;
- explain that deleting a Drive document and removing an already-imported NotebookLM source are different operations.

The personal NotebookLM API currently does not provide the source deletion lifecycle required for full automated reconciliation. The Drive adapter must not claim to remove stale NotebookLM sources.

## 8. Authentication and least privilege

OAuth implementation is not authorized by this architecture document. Before coding:
- verify the current Google Drive API OAuth scope definitions;
- choose the narrowest scope that supports creating and updating only app-managed files;
- confirm whether Google Docs API and Drive API scopes are both required;
- review verification/consent-screen requirements and unverified-app warnings;
- use PKCE and state/nonce protections where applicable;
- keep access and refresh tokens in secure platform storage;
- never put a user refresh token in GitHub Actions, a public repository, browser local storage, or a release artifact;
- support token revocation and disconnected states;
- obtain a separate security/privacy review for any server-side token handling.

Do not assume a Drive scope or consent screen is approved merely because it works in a local test.

## 9. Sync conflict and failure handling

| Condition | Required behavior |
|---|---|
| OAuth revoked/expired | Mark needs_auth; do not retry indefinitely |
| Rate limit / transient 5xx | Bounded exponential backoff with jitter |
| File ID missing | Mark stale; do not create a duplicate until the user confirms |
| File edited outside the app | Mark conflict; preserve both versions |
| Pack rights revoked | Block further sync and provide a safe removal/retirement notice |
| One source fails | Continue only where safe; report partial status |
| NotebookLM has not refreshed yet | Show waiting-for-NotebookLM-refresh; do not claim sync complete |
| Studio output is old | Ask the learner to regenerate and review it |

A successful Drive document update means only that the Drive source was updated. It does not prove that NotebookLM has already refreshed it or that a Studio artifact is current.

## 10. Privacy and data minimization

- Sync only public, rights-approved Pack sources by default.
- Never sync learner essays, speaking transcripts, chat logs, private notes, or progress records automatically.
- If personal learning materials are supported in the future, require a separate user action and explicit privacy notice.
- Keep private Drive file IDs, account references, and error details out of public telemetry.
- Provide a per-Pack disconnect and a full integration revocation path.
- Explain that previously imported NotebookLM sources and generated Studio artifacts may remain in the user's account after Drive authorization is revoked.

## 11. Rollout gates

P0 — Architecture and documentation:
- complete this design;
- define a private sync manifest;
- document source lifecycle and user consent.

P1 — Local/sandbox prototype:
- dedicated Google test account;
- create one synthetic Doc;
- update the same file ID;
- detect external edits;
- test token revocation and rate limiting;
- verify NotebookLM Drive-source refresh manually.

P2 — User opt-in beta:
- security/privacy review;
- OAuth consent and scope approval;
- per-source status and conflict UI;
- tested disconnect and deletion semantics;
- no public launch until the manual acceptance report passes.

P3 — General availability:
- documented quotas, supported account types, retention, error recovery, and support process;
- ongoing integration regression tests.

## 12. Current implementation status

This is a design document only. No Google OAuth client, Drive folder, Google Doc, user token, Drive file ID, or live sync operation has been created. The feature remains optional and disabled. Public ZIP/PDF/Markdown downloads remain fully usable without Drive access.
