# Private automatic-transcript intake audit

The manually triggered **Private transcript intake audit** workflow reads the
repository Actions secret `PRIVATE_TRANSCRIPT_1517` in memory. It does not
write the source text to a file, cache, artifact, test report, or repository
content. Its output contains only aggregate counts and fixed status fields.

Run it from **Actions → Private transcript intake audit → Run workflow**.
The workflow is intentionally limited to `workflow_dispatch`; pull-request,
fork, push, and scheduled workflows do not receive this secret.

The input is an automatically generated transcript and may contain
speech-recognition errors, omissions, or speaker-attribution mistakes. The
audit reports `asr_accuracy: unverified` and
`educational_assessment: not_performed`. It is an intake/shape diagnostic
only—not a transcript correction, IELTS assessment, skill evaluation, or
evidence of educational effectiveness.

No raw transcript excerpts or derived content are eligible for the public
Knowledge Pack through this workflow. The frozen `registry/sources.json`
remains unchanged. The workflow does not upload artifacts or enable caching.
