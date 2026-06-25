# Media To Learning Notes

Public repository for the `video-to-learning-notes` Codex skill.

The repository name describes the broader workflow: converting media, subtitles, and transcripts into reusable learning notes. The installable Codex skill keeps its original runtime name, `video-to-learning-notes`, so existing prompts can continue to call `$video-to-learning-notes`.

## What It Does

This skill turns video links, local video/audio files, subtitles, or existing transcripts into high-density learning notes.

It coordinates:

- source routing across local files, transcripts, subtitles, and platform links;
- optional provider handoff for platforms such as Douyin or future media providers;
- ASR planning for existing captions, cloud ASR, local ASR, or user-provided transcripts;
- transcript quality checks;
- structured learning-note generation;
- optional Obsidian inbox output;
- cleanup of temporary transcripts, media chunks, and ASR artifacts after review.

It is not a platform bypass tool. It does not store cookies, tokens, API keys, or account state, and it should only be used on content the user has the right to access and process.

## Download

- Source: [`video-to-learning-notes/`](video-to-learning-notes/)
- Zip package in this repository: [`dist/video-to-learning-notes.zip`](dist/video-to-learning-notes.zip)
- Release download: use the latest release asset named `video-to-learning-notes.zip`

## Install

Download the zip package and extract it into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
unzip video-to-learning-notes.zip -d ~/.codex/skills
```

Restart Codex after installation so the skill list reloads.

## Use

Ask Codex to use the skill:

```text
Use $video-to-learning-notes to turn this video/audio/subtitle/transcript into a reusable learning note.
```

For platform links, this skill may need an optional provider skill or tool. For local files, subtitles, and transcripts, it can proceed without platform downloaders.
