# NotebookLM API Capability and Integration Matrix

- Issue: #598.
- Research baseline: 2026-12-21.
- Recheck before implementation: Google API status, eligibility, scopes, quotas, and preview terms can change.
- Decision: API integration is optional. Public GitHub download and learner-managed import remain the default path.

## 1. Do not conflate the two Google APIs

Google documentation describes two distinct API surfaces:

1. Gemini Notebook API for personal NotebookLM accounts, currently documented as Early Access / Public Preview.
2. Gemini Notebook for business/enterprise APIs, a separate Google Cloud product with separate licensing, project setup, authentication, and source-management contracts.

The enterprise API is not a fallback credential for the personal NotebookLM app. The Edition must detect and document which product/account class is being integrated; never silently switch products or assume Workspace eligibility.

Official references:
- Personal Gemini Notebook API: https://ai.google.dev/gemini-api/docs/notebooklm
- Personal API roadmap: https://ai.google.dev/gemini-api/docs/notebooklm/roadmap
- Personal API quotas: https://ai.google.dev/gemini-api/docs/notebooklm/quotas
- Enterprise Gemini Notebook API: https://cloud.google.com/gemini/enterprise/notebooklm/docs

## 2. Personal API capability matrix

The following is a dated snapshot of the personal API documentation, not a permanent guarantee.

| Capability | Documented status | Edition decision |
|---|---|---|
| Create Notebook | Available in preview | Optional user-authorized adapter |
| List Notebook metadata | Available in preview | Optional inventory feature |
| Get/update Notebook metadata | Basic operations documented | Do not assume full Notebook content retrieval |
| Add text/Markdown source | Available | Supported candidate ingestion path |
| Add uploaded file source | Available | Supported candidate ingestion path |
| Add web URL source | Available | Imported text may be incomplete; verify source content |
| Add YouTube source | Available | Requires usable/public captions or transcript |
| List/get source metadata and status | Available | Use for import-state reporting |
| Delete Notebook/source | Not currently supported in the personal API contract reviewed | Never promise API cleanup |
| Add Google Drive URL directly | Roadmap / not available in reviewed personal API contract | Use Drive UI sync workflow instead |
| Read complete Notebook content | Roadmap / not available in reviewed contract | Do not build an export or backup promise on it |
| Generate Studio artifacts through API | Roadmap / not available in reviewed contract | Generate in NotebookLM UI |

Basic Notebook metadata operations are not the same as reading all sources, notes, chat history, or Studio outputs. The Edition must not claim backup, full export, deletion, or complete synchronization where the API does not provide those operations.

## 3. Account and quota constraints

At the research baseline:
- Personal API access is documented for personal Google accounts; Google Workspace account support is not available in the reviewed preview contract.
- Free account quota: up to 100 Notebooks and 50 sources per Notebook.
- Plus: up to 200 Notebooks and 100 sources per Notebook.
- Pro: up to 500 Notebooks and 300 sources per Notebook.
- Ultra: up to 500 Notebooks and 600 sources per Notebook.
- A source may be up to 500,000 words or 200 MiB, subject to the source type and current service rules.
- Read/write project rate limits and source-creation/upload per-user rate limits apply. The reviewed quota page documents 100 RPM project-level read/write and 20 RPM per-user create/upload limits for the corresponding operations.

These limits must be re-read from the live official quota page before every release that changes the integration. The app UI and the user's actual account quota remain authoritative.

## 4. Enterprise API is a separate adapter

The enterprise API is documented through Google Cloud and may support a different set of source types and management operations, including Drive-backed Docs/Slides under its own auth and licensing model.

Do not implement enterprise support by adding a conditional branch to the personal adapter. Use a separate adapter with:
- explicit product identifier and eligibility checks;
- Google Cloud project and service enablement checks;
- organization-approved OAuth/service identity and scopes;
- tenant boundaries and admin consent;
- enterprise-specific source and deletion semantics;
- separate quotas, audit, privacy, and retention controls.

The public GitHub Pack workflow must remain independent of this integration.

## 5. Recommended adapter contract

If and when the personal API becomes available to a consenting user, isolate it behind an adapter with operations such as:

- capability discovery and account eligibility check;
- list notebooks;
- create a new Notebook;
- add a source from a Pack file or supported URL;
- list/get source import status;
- report unsupported operations and partial failures.

Do not expose unsupported delete, full-content export, or Studio-generation methods in the adapter interface. Do not simulate deletion by creating a replacement Notebook and claiming the old one was deleted.

### Idempotency

Because the personal API contract reviewed does not provide source deletion:
- Persist the remote Notebook ID and source IDs only in a user-controlled private state store.
- Compute the local source SHA-256 before upload.
- Before adding a source, inspect the stored mapping and current remote source inventory where supported.
- Never append the same source repeatedly after a retry.
- If a Pack update changes content and the API cannot replace/delete the old source, recommend a fresh versioned Notebook rather than mixing stale and current copies.
- Record incomplete reconciliation as a visible warning, not a success.

### Rate limits and retries

- Respect server rate-limit responses.
- Use exponential backoff with jitter for transient 429/5xx failures.
- Bound retries and total execution time.
- Do not retry permanent authorization, unsupported-operation, or invalid-source errors.
- Make the workflow resumable from persisted source IDs and content digests.
- Report per-source success/failure; do not mark a whole Notebook synchronized when only some sources were accepted.

## 6. Authentication and security requirements

- Use Google's documented OAuth flow for the exact API product and account type.
- Request only scopes required for the selected operations.
- Never ask users to paste access tokens, refresh tokens, passwords, or private Notebook URLs into GitHub Issues, Discussions, or Pages.
- Never store Google credentials in public repository files, Pack manifests, release assets, or Pages JavaScript.
- Use GitHub Actions secrets only for a project-owned automation account if a separately approved product decision requires one; do not reuse an individual's token.
- For personal accounts, prefer a user-authorized local/client-side integration only after a security review. A shared server-side token would cross user boundaries and is not acceptable.
- Keep Drive OAuth and NotebookLM API OAuth as separate permissions until official documentation proves they can be safely combined.

## 7. Rollout policy

Phase 0 — No API dependency:
- publish Markdown/PDF/ZIP from GitHub;
- let the learner create and manage their own Notebook;
- keep Pages and Releases fully usable without Google credentials.

Phase 1 — Personal API preview experiment:
- feature flag disabled by default;
- explicit opt-in and account eligibility check;
- create a new Notebook only after user confirmation;
- import one small synthetic Pack;
- verify source status and citations manually;
- do not claim source replacement, deletion, full export, or Studio automation.

Phase 2 — Stable adapter:
- only after Google publishes a stable API contract and required source lifecycle operations;
- add automated integration tests with a dedicated non-personal test account;
- document supported account classes and quotas;
- preserve manual import as a fallback.

Phase 3 — Enterprise adapter:
- separate product decision and security review;
- no shared assumptions with the personal API.

## 8. Go/no-go criteria

Do not ship a user-facing API integration until all are true:
- official API terms and preview status have been reviewed;
- supported account types and scopes are verified;
- create/add/list/status operations pass with a dedicated test account;
- retries are idempotent and do not duplicate sources;
- stale-source behavior is explicit and safe;
- no unsupported deletion or full-sync promise is made;
- credentials are user-controlled and isolated;
- a manual import path remains available;
- an integration acceptance report records the exact API version/date and test account class without personal identifiers.

## 9. Current implementation status

This document is an integration decision and capability matrix. No Google OAuth client, API credential, Workspace connection, personal Notebook, or live NotebookLM API operation has been created or tested by this repository change. The API adapter remains optional and not yet enabled.
