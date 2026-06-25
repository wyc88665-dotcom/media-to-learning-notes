# Provider Dependencies

Use this reference when the workflow needs a platform-specific source provider, such as a Douyin downloader, future Bilibili downloader, browser-based exporter, or user-installed media tool.

## Core Rule

This skill must be portable. Never assume another machine has the same private skills, provider scripts, cookies, browser state, API keys, or local paths.

Treat source providers as optional capabilities:

- If present, use them.
- If missing, explain the missing capability and continue with a fallback plan.
- If installable, offer installation or setup instructions before attempting the route.
- If unavailable or unstable, ask the user to provide a local video/audio file, captions, or transcript.

## Runtime Capability Check

Before invoking a provider, check only the relevant capability:

- Skill provider: whether the provider skill exists in the current skill list or known skill roots.
- Script provider: whether the expected script exists and is executable.
- CLI provider: whether the command exists and can show `--help` or version output.
- Browser-dependent route: whether the user explicitly wants to use browser login state.
- Cloud/API route: whether the user selected that route and can provide credentials transiently.

Do not run broad filesystem scans for providers. Keep checks narrow and explain the checked scope when reporting.

## Missing Provider Fallback

When a provider is missing, respond with a compact decision set:

1. Install or enable the source provider if the user wants link-based acquisition.
2. Ask the user to provide the downloaded video or audio file.
3. Ask the user to provide platform captions or a transcript.
4. If appropriate, use a lawful generic downloader after checking platform constraints.

Do not present provider absence as a failure of the note workflow. It only blocks automatic source acquisition.

## Sharing Modes

Use one of these modes when packaging or sharing this skill:

### Lightweight mode

Share only `video-to-learning-notes`.

- Best when recipients may process many source types.
- Recipients can still use local media, subtitles, or transcripts.
- Platform links require them to install or provide a matching provider.

### Recommended mode

Share `video-to-learning-notes` plus a short optional-provider list.

- Example optional providers: `douyin-video`, future `bilibili-video`, browser export route, local ASR.
- The main skill remains stable while providers can be updated independently.

### Bundle mode

Share `video-to-learning-notes` together with selected provider skills.

- Best when recipients need the same source routes immediately.
- Higher maintenance cost because platform-specific providers can break independently.
- Keep providers as separate folders even inside the bundle so each can be upgraded independently.

## Upgrade Boundary

Keep provider responsibilities separate:

- Provider owns platform parsing, download discovery, metadata, and source acquisition failures.
- This skill owns workflow planning, transcription strategy, transcript QA, note generation, Obsidian output, and cleanup.

If a provider breaks, upgrade or replace that provider. Do not rewrite the note workflow unless the handoff contract changes.

## Handoff Contract

A provider should return or save at least one of:

- Local video path
- Local audio path
- Caption/subtitle path
- Transcript path
- Minimal metadata such as title, source URL, duration, and source platform when safely available

This skill can continue from any of those artifacts. Prefer local file paths over embedding large content in command output.

## Safety Boundaries

- Do not preserve cookies, tokens, API keys, or account identifiers in provider docs or generated outputs.
- Do not instruct users to bypass paywalls, login restrictions, DRM, or access controls.
- Do not copy one user's private provider credentials into a shared bundle.
- Do not hard-code a private path from the creator's machine into a shared skill.
