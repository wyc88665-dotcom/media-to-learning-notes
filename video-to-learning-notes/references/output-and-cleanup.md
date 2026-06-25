# Output And Cleanup

Use this reference before writing notes or deleting artifacts.

## Output Policy

- After the full run, report two review artifacts: transcript and note.
- Save the final note to the user's Obsidian inbox when the inbox path is known or confirmed.
- Do not impose Obsidian-specific formatting. Use normal Markdown shaped by the content.
- If the inbox path is unknown, ask the user to confirm it before writing there. Do not guess from unrelated vaults unless the user has established a stable path in the current task.

## Suggested Artifact Names

Use stable, readable names:

- Transcript: `<source-title-or-id>_transcript.txt`
- Note: `<source-title-or-id>_learning-note.md`
- Run log, if needed: `<source-title-or-id>_run-log.md`

Avoid storing source URLs, tokens, cookies, or API keys in filenames or content.

## Cleanup Policy

Before user confirmation:

- Keep transcript and note.
- Keep only intermediate files needed for review, rerun, or debugging.
- Remove temporary chunks when they are no longer needed and the transcript is verified.

After user confirms the note is acceptable:

- Delete transcript.
- Delete intermediate media, audio chunks, ASR JSON, temporary logs, and scratch notes unless the user asks to keep them.
- Retain only the final note.

If cleanup is risky because paths are ambiguous, show the exact files to be deleted and ask for confirmation.

## Final Report

State:

- Source route used.
- Transcript path before cleanup, if still present.
- Note path.
- Whether cleanup is pending or completed.
- Any unresolved quality risk.
