# NotebookLM Learning Edition — Glossary

| Term | Definition |
|---|---|
| Edition | The shared product contract and aggregate collection of independently versioned Packs. |
| Pack | A focused, independently versioned set of learning sources that can be imported and used on its own. |
| Source | One self-contained, rights-approved learning document with a stable ID and integrity metadata. |
| Source ID | A stable identifier for a learning unit; it should remain stable while the unit's meaning and identity remain the same. |
| Edition version | SemVer identifying the Edition contract and an immutable aggregate Pack composition. |
| Pack version | SemVer identifying one Pack's content and source contract, independent of other Pack versions. |
| Publisher | The deterministic build and validation process that turns approved sources into Release assets. |
| Manifest | Machine-readable inventory of source IDs, paths, digests, sizes, budgets, rights scope, and Pack metadata. |
| Content digest | SHA-256 hash of the exact source bytes used to bind review and publication approval to a specific content revision. |
| Rights scope | The exact Edition, Pack, digest, formats, territories, audiences, operations, and validity period a permission covers. |
| Content review | Human review of educational accuracy, clarity, and usefulness. |
| Privacy review | Human review of the exact source digest for learner-private data, personal information, credentials, and confidential material. |
| Publication approval | Separate authorization to distribute the exact reviewed content publicly. |
| Related source | A source ID referenced by another source; the Publisher requires the reference to resolve within the same Pack. |
| Learning map | A structured overview of concepts, prerequisites, and dependencies in a Pack. |
| Retrieval practice | Learning by recalling information before looking at the explanation or answer. |
| Studio artifact | An Audio Overview, Video Overview, Mind Map, Flashcards, Quiz, Study Guide, Slide Deck, Infographic, Data Table, or other NotebookLM-generated output. |
| Manual acceptance report | Evidence that a specific Pack version was imported and tested in NotebookLM using the required scenarios. |
| NotebookLM-verified | A status reserved for the exact Pack version with a reviewed passing manual acceptance report; schema validation alone is insufficient. |
| Drive Publisher | An optional adapter that creates and updates stable Google Docs files in a user's authorized Drive. |
| Drive-backed source | A Google Drive document the learner has added to NotebookLM and which NotebookLM may refresh when the original file changes. |
| Personal NotebookLM API | Google's API surface for eligible personal NotebookLM accounts; distinct from the enterprise API. |
| Enterprise NotebookLM API | A separate Google Cloud product/API with different licensing, authentication, and capabilities. |
| Source retirement | A published notice that a source is no longer current; it does not automatically delete a user's Drive file or NotebookLM source. |
| Immutable Release | A GitHub Release and tag that are never moved or overwritten; changes require a new version. |
