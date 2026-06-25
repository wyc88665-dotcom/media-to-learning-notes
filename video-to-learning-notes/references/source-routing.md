# Source Routing

Use this reference when deciding how to obtain source content.

## Routing Rules

1. **Existing transcript or subtitle**
   - Start from the text.
   - Check whether it is complete, ordered, and readable.
   - Clean only what is needed before note generation.

2. **Local audio or video file**
   - Do not download anything.
   - Probe with `scripts/probe_media.py`.
   - Decide whether audio-only ASR is enough or whether screen/OCR context is needed.

3. **Douyin link**
   - Normalize `user/self?...modal_id=<id>` links to `https://www.douyin.com/video/<id>` when needed.
   - Prefer the existing `douyin-video` skill if available. Keep it independent so its downloader can be upgraded separately.
   - Use the Douyin skill for acquisition only. Use this skill for transcription, note generation, output management, and cleanup.
   - If sharing this skill to another machine, do not assume `douyin-video` exists. Follow `provider-dependencies.md` for detection and fallback.
   - If the Douyin skill fails because of platform changes, login state, cookies, network, or dependency drift, report the specific failure and offer lawful alternatives.

4. **Other platform links**
   - Look for a source-specific skill or documented local tool first.
   - Do not invent platform-specific bypass logic.
   - State whether login, cookie, browser state, or user-provided exported media is required.
   - For future platforms such as Bilibili, prefer a separate provider skill or adapter rather than copying all logic into this skill.

5. **Web video or generic URL**
   - Inspect the page/source only as needed.
   - Prefer official download/export/caption routes where available.
   - If access requires the user's account, use browser-state tools only with explicit user intent and avoid exposing cookies or tokens.

## What Belongs Here vs Provider Skills

This skill owns:

- Input classification
- Provider selection
- ASR planning
- Transcript quality check
- Note generation with PE
- Obsidian output and cleanup

Provider skills or adapters own:

- Platform URL parsing
- Download URL discovery
- Platform-specific metadata
- Platform-specific failure handling

Do not merge provider code into this skill unless the provider is small, stable, and not worth maintaining independently.
