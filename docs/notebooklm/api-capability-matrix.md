# NotebookLM / Gemini Notebook capability matrix

Last revalidated: 2026-12-22 against Google's official developer documentation.

Google now calls the consumer product **Gemini Notebook** (formerly NotebookLM).
Its consumer REST API is an **Early Access Public Preview** at
`https://notebook.googleapis.com`. This is distinct from the separately licensed
NotebookLM Enterprise API.

## Official API eligibility and authentication

| Item | Current contract |
|---|---|
| Product | Gemini Notebook API v1, Early Access Public Preview |
| Eligible account | Personal Google Account only during preview |
| Google Workspace | Not supported; requests return `403 WORKSPACE_ACCOUNT_NOT_SUPPORTED` |
| First-use requirement | The account must sign in to Gemini Notebook once before API use |
| Authentication | OAuth 2.0 bearer token |
| Read/write scope | `https://www.googleapis.com/auth/notebook` |
| Read-only scope | `https://www.googleapis.com/auth/notebook.readonly` |
| API keys | Not accepted |
| Quota project | Send `x-goog-user-project` when using Application Default Credentials |
| Dependencies | The adapter uses Python standard library only; OAuth token refresh is supplied by the caller |

The API is not enabled by an API key from Google AI Studio. The caller must
enable `notebook.googleapis.com` in a Google Cloud project, configure OAuth,
and provide a fresh access token through the adapter's `token_provider`.

## Supported and unsupported operations

| Capability | Official personal API | Repository adapter |
|---|---:|---:|
| List / get notebooks | Yes | Implemented |
| Create notebook | Yes | Implemented; explicit authorization required |
| Rename notebook | Yes | Implemented; explicit authorization required |
| List / get sources | Yes | Implemented |
| Add public HTTPS page / YouTube URL | Yes | Implemented; Drive URLs are rejected |
| Add inline text / Markdown | Yes | Implemented |
| Upload supported local file | Yes, up to 200 MiB | Implemented with multipart upload |
| Poll source processing state | Yes | Implemented with bounded polling |
| Delete notebook / source | No | Unsupported |
| Ask questions / retrieve notebook answers | No | Unsupported |
| Read full ingested source content | No | Unsupported |
| Add Google Drive URL as a source | No | Unsupported; use the separate Drive publishing workflow |
| Generate Audio Overviews, slides, or other Studio artifacts | No | Unsupported |
| Google Workspace account support | No | Unsupported during preview |

The official roadmap lists Workspace support, deletion, Drive URLs, notebook
information retrieval, and artifact generation as future work. No delivery dates
are assumed.

## Limits and quotas

| Limit | Official value |
|---|---:|
| Maximum inline `text_content` payload | 1,000,000 bytes (1 MB) |
| Maximum source length | 500,000 words |
| Maximum uploaded file | 200 MiB |
| Maximum notebook/source display name | 500 characters |
| Per-project read requests | 100 RPM |
| Per-project write requests | 100 RPM |
| Per-user `CreateSource` | 20 RPM |
| Per-user `UploadSource` | 20 uploads/minute |
| Per-user other methods | 60 RPM per method |

Account capacity also follows the user's subscription tier:

| Tier | Notebooks per user | Sources per notebook |
|---|---:|---:|
| Free | 100 | 50 |
| Plus | 200 | 100 |
| Pro | 500 | 300 |
| Ultra | 500 | 600 |

The adapter honours server `RetryInfo` for HTTP 429 responses and uses bounded
exponential backoff with jitter for safe reads/updates. It does **not** replay
ambiguous POST writes after a transport failure or 5xx response, because the
server may already have accepted the create/upload.

## Repository adapter and safety contract

Implementation: `scripts/notebooklm/gemini_notebook_api.py`.

- Optional integration; the GitHub Releases / Pages pipeline does not require
  Google credentials.
- OAuth tokens are injected through a caller-provided function. Tokens,
  refresh tokens, and OAuth client secrets are never written to the repository
  or the adapter's state file.
- Every create, update, and upload method requires `authorized=True`.
- `NotebookLMStateStore` stores only notebook/source resource names, local
  content digests, display names, MIME types, and timestamps. It is intended
  for a user-controlled private path outside the repository.
- `create_notebook_once` and `add_source_once` use the private state mapping
  and check remote names before creating resources. A same-name/different-content
  source is blocked because the official API cannot delete or replace sources.
- If a POST result is ambiguous, the adapter does not retry it. It reports the
  condition and requires the caller to inspect the NotebookLM source list and
  explicitly reconcile it with `bind_existing_source(...,
  verified_by_user=True, authorized=True)`.
- The adapter does not silently fall back to unofficial browser-cookie clients
  or undocumented endpoints.
- File uploads use the official multipart endpoint and can buffer up to the
  documented 200 MiB limit in memory. Resumable streaming upload is not yet
  implemented; avoid concurrent large uploads.

## Official MCP server

Google also publishes a remote MCP server at
`https://notebook.googleapis.com/mcp`. It exposes notebook/source management
tools but its file upload limit is 4 MiB. It does not provide notebook chat,
source-content retrieval, deletion, or Studio generation. The REST adapter is
used here for file uploads larger than the MCP limit.

## Separate integrations

- **NotebookLM Enterprise API:** a separate Google Cloud product with separate
  licensing, IAM roles, endpoints, and capabilities. It is not treated as a
  drop-in replacement for the personal API.
- **Google Drive publishing:** a separate OAuth/Drive API adapter. The personal
  Gemini Notebook API rejects Drive and Google Docs URLs as source URLs; a
  Drive upload is a publishing/synchronization step, not proof that NotebookLM
  has ingested the file.
- **Unofficial community clients:** tools that reuse browser cookies or
  undocumented web endpoints are not part of the default integration because
  they can break and carry broader account-session risk.

## Official references

- [Gemini Notebook API overview](https://developers.google.com/notebook/docs)
- [Authentication and OAuth scopes](https://developers.google.com/notebook/docs/authentication)
- [REST API reference](https://developers.google.com/notebook/reference/rest)
- [Sources, file uploads, status, and errors](https://developers.google.com/notebook/docs/sources)
- [Rate limits and account quotas](https://developers.google.com/notebook/docs/rate-limits)
- [API roadmap](https://developers.google.com/notebook/docs/roadmap)
- [Official MCP server](https://developers.google.com/notebook/docs/mcp)
- [NotebookLM Enterprise API](https://docs.cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/api-notebooks)

All preview behavior must be rechecked against these official pages before a
release because Google may change preview contracts without notice.
