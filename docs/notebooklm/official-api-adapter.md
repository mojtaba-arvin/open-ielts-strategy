# Official Gemini Notebook API adapter

This adapter is an optional automation path for the consumer Gemini Notebook
(formerly NotebookLM) API. It creates notebooks and sources; it does not chat
with a notebook or generate Studio artifacts.

## Prerequisites

1. Use a personal Google Account. The public-preview API does not support
   Google Workspace accounts.
2. Sign in to Gemini Notebook once with that account.
3. Enable `notebook.googleapis.com` in a Google Cloud project.
4. Configure OAuth 2.0 and grant
   `https://www.googleapis.com/auth/notebook`. API keys are not accepted.
5. For Application Default Credentials, include the project ID as
   `x-goog-user-project`.

Example local setup:

```sh
gcloud services enable notebook.googleapis.com --project="$PROJECT_ID"
gcloud auth application-default login \
  --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/notebook"
```

The OAuth client configuration and all tokens must remain outside this
repository. Access tokens expire; the adapter calls the supplied token
provider for each request so it can refresh them.

## Minimal Python example

```python
import os
import subprocess
from pathlib import Path

from scripts.notebooklm.gemini_notebook_api import (
    GeminiNotebookApi,
    NotebookLMStateStore,
)

def access_token():
    return subprocess.check_output(
        ["gcloud", "auth", "application-default", "print-access-token"],
        text=True,
        stderr=subprocess.DEVNULL,
    ).strip()

state = NotebookLMStateStore(
    Path.home()
    / ".local"
    / "state"
    / "open-ielts-strategy"
    / "notebooklm-state.json"
)
api = GeminiNotebookApi(
    access_token,
    quota_project_id=os.environ["GOOGLE_CLOUD_PROJECT"],
    state_store=state,
)

notebook, created = api.create_notebook_once(
    "open-ielts-edition-2026",
    "Open IELTS Strategy 2026",
    authorized=True,  # Set only after the user explicitly approves this write.
)

source, source_created = api.add_source_once(
    notebook["name"],
    display_name="Release guide",
    file_path=Path("dist/release-guide.pdf"),
    authorized=True,  # Explicit authorization is required for every write.
)
source = api.wait_for_source(source["name"], timeout_seconds=180)
print(source["state"])  # ACTIVE or FAILED
```

The example intentionally does not print or persist the access token. The
private state file stores only resource IDs, content digests, display names,
MIME types, and timestamps; on POSIX systems it is written with mode `0600`; on Windows, keep the parent directory ACL private. Keep it
outside the repository and back it up only through a private mechanism.


The adapter rejects web URLs with embedded credentials or fragments, local hostnames, and private/non-public IP literals. It also rejects Google Drive URL hosts; Drive remains a separate integration. Public reachability is ultimately enforced by Google's API. Local upload paths must be regular non-symlink files, and the reader enforces the byte limit while reading. On POSIX systems, existing state files are changed to mode `0600`; Windows relies on the parent directory ACL. Symlink state paths are rejected.

## Idempotency and recovery

- Prefer `create_notebook_once` and `add_source_once` over the low-level
  create methods. They use the private state store and check remote resources
  before creating anything.
- A repeated call with the same local source digest returns the mapped remote
  source rather than appending another copy.
- Reusing a display name for different content is blocked. The API has no
  delete/replace operation; create a new versioned notebook instead.
- A transport failure after a POST is ambiguous. The adapter does not replay
  non-idempotent POSTs on network errors or 5xx responses. Inspect the remote
  source list before retrying.
- If a source exists remotely but the local state mapping was lost, verify its
  content in Gemini Notebook and then explicitly bind it with
  `bind_existing_source(..., verified_by_user=True, authorized=True)`.
- HTTP 429 responses honor Google's `RetryInfo`; safe reads and display-name
  updates use bounded exponential backoff with jitter.

## Deliberate limitations

The personal API cannot delete notebooks/sources, query notebooks, return full
source content, ingest Drive URLs, or create Audio Overviews/slides/other Studio
artifacts. Drive publishing is a separate integration and does not imply
NotebookLM ingestion. The official MCP server has a 4 MiB upload limit; this
REST adapter uses the multipart upload endpoint (up to 200 MiB) and currently
buffers the file in memory. Resumable streaming uploads are not implemented.

See [the capability matrix](api-capability-matrix.md) for the current supported
surface, account quotas, and official Google references.
