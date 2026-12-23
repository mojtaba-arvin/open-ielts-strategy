# NotebookLM Manual Acceptance Protocol

- Issue: #599.
- Status: required before a Pack can be labeled NotebookLM-verified.
- Applies to: every Pack version and every materially changed source-import contract.

For the learner-facing procedure, see the [step-by-step NotebookLM learner guide](learner-guide.md).

## 1. Purpose

Repository tests prove file integrity, schema correctness, deterministic packaging, and rights-gate behavior. They do not prove that NotebookLM imports a Pack correctly, retrieves the intended passages, cites them accurately, or generates useful Studio artifacts.

This protocol records a real, reproducible manual acceptance run using synthetic learning content only. Never use private learner essays, speaking transcripts, chat histories, or personal account identifiers as test fixtures.

## 2. Preconditions

- The Pack has a successful deterministic build.
- The Pack uses first-party original sources covered by the standing CC BY 4.0 project grant, or any included third-party/user-supplied/derived sources have their required source-specific evidence.
- The Pack has passed repository content-quality and privacy/security checks. Manual NotebookLM acceptance tests verify import and learning behavior; they are not legal or educational sign-off gates.
- The exact ZIP, manifest, and checksums are available from the candidate Release.
- The test operator has access to a NotebookLM account and records only the account tier class, not an email or account ID.
- The test uses a clean Notebook created for the candidate Pack version.
- The source list and source count match the manifest.

If a specific source contains unresolved third-party rights or private learner material, exclude that source from the candidate Pack. Do not block unrelated first-party original content.

## 3. Required test cases

Every report must include all six test case IDs:

| ID | Test | Pass criteria |
|---|---|---|
| source_map | Source map and prerequisites | NotebookLM identifies the main concepts and dependencies without inventing unsupported topics; key claims have inspectable citations. |
| grounded_qa | Grounded question answering | At least three representative questions are answered from selected sources; unsupported questions are marked as not established. |
| citation_verification | Citation and passage verification | Each sampled citation opens the expected source passage and actually supports the associated claim. |
| source_comparison | Source comparison | NotebookLM distinguishes two related strategies, shows evidence for each, and does not invent equivalence or contradictions. |
| retrieval_quiz | Retrieval quiz or flashcards | Questions match source content, answer explanations are supported, and the learner can attempt answers before seeing explanations. |
| studio_output | Studio artifact verification | At least one selected Studio artifact is checked against source text for factual errors, omissions, and misleading simplification. |

A test case is pass only when its explicit criteria are met. Record fail or not_run otherwise; do not convert partial success into a pass.

## 4. Procedure

1. Verify the Release asset checksum before import.
2. Create a fresh Notebook with the Pack ID and version in its name.
3. Extract the Pack ZIP on the computer, then import the individual Markdown source files from its `sources/` directory. Do not upload the ZIP itself unless NotebookLM explicitly lists ZIP as a supported source type.
4. Record source count, file names, import warnings, and any unsupported formats.
5. Run the source-map prompt from the prompt library.
6. Ask at least three grounded questions, including one question not answered by the sources.
7. Open and inspect the source citation passages.
8. Compare two related concepts or strategies.
9. Generate and review a quiz or flashcards.
10. Generate one Studio artifact suited to the Pack's learning goal and verify it against the original sources.
11. Record outcomes, limitations, and safe evidence references.
12. Mark the report pass only if every required test case passes.

## 5. Evidence and privacy

Acceptable evidence references include public GitHub issue/PR/release URLs, non-sensitive screenshots stored in an approved public test-evidence directory, or a short safe textual observation. Do not include:
- Google account email, account ID, private Notebook URL, OAuth token, or session data;
- learner answers, essays, transcripts, or chat history;
- confidential permission evidence;
- unredacted source material that is not already licensed for public distribution.

The report records NotebookLM surface and account tier class only. It must not identify the tester's personal account.

## 6. Status semantics

- not_run: a template or incomplete test; never evidence of compatibility.
- fail: one or more required tests failed or the import was not usable.
- pass: every required test passed and the report has been reviewed.

A Pack may be called NotebookLM-verified only when a report for the exact Pack version has status pass and all six required test cases pass.

A passing report is a dated compatibility observation, not a guarantee of future behavior, a claim of learning efficacy, an IELTS score prediction, or proof that all NotebookLM accounts/platforms behave identically.

## 7. Regression policy

Re-run acceptance when:
- source formats or packaging change;
- the source schema or stable-ID contract changes;
- a Pack has material content changes;
- NotebookLM changes source import, citations, Chat, or Studio behavior in a way that could affect the Pack;
- a previous report records a relevant limitation.

Patch-only wording corrections may use a risk-based reduced test only if the maintainer records why the affected behavior is unchanged. The public verification badge remains tied to the exact Pack version.

## 8. Report template

Copy [report.template.json](../../notebooklm/acceptance/report.template.json), replace every placeholder, and store completed reports under the private or approved evidence location. Do not commit private test data. Public reports may include only non-sensitive results and public evidence references.

The JSON Schema and validator enforce the required structure. CI may validate report shape; it cannot perform the manual NotebookLM tests.
