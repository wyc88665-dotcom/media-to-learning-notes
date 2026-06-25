# ASR And Parsing Options

Use this reference before choosing how to parse the source content.

## Plan By Content Type

- **Short opinion or experience video**: audio ASR is usually enough; prioritize speed and transcript quality.
- **Course or tutorial**: audio ASR plus possible slide/screen context; ask whether visual steps matter.
- **Technical tutorial or coding demo**: audio ASR alone may miss commands, UI states, and code. Consider frame extraction, OCR, or asking for source files.
- **Interview, podcast, or meeting**: prioritize speaker clarity, segment coverage, and complete transcript.
- **Private/internal material**: prefer local ASR or user-provided transcript unless the user explicitly approves cloud processing.
- **Existing subtitle/transcript**: use it first; only run ASR if it is incomplete or poor quality.

## Options To Present

Present only relevant options. Typical choices:

1. **Existing subtitles/transcript**
   - Pros: fastest, no external upload, low cost.
   - Cons: may be incomplete, noisy, or missing spoken detail.

2. **Cloud ASR**
   - Pros: usually high accuracy, fast, supports batching.
   - Cons: requires API key, uploads audio to provider, subject to limits/cost.
   - Before running: check current official rate limits, file limits, supported formats, and authentication method.

3. **Local ASR**
   - Pros: private, no API key, no provider upload.
   - Cons: slower, requires local model/dependencies, quality depends on hardware/model.

4. **Platform-generated captions**
   - Pros: quick when available.
   - Cons: may be unavailable, incomplete, or less accurate than ASR.

5. **User-provided source export**
   - Pros: avoids platform download fragility.
   - Cons: requires user action.

## Rate Limit And Batch Rules

- Never rely on stale remembered limits when a cloud provider is selected. Check official docs or current provider configuration before the run.
- For unknown concurrent-request limits, use conservative concurrency and degrade on errors.
- Run a small sample first to verify endpoint, model, payload, auth header, and output shape.
- Split audio by both payload size and expected transcript length. Passing file-size limits does not guarantee output will not be truncated.
- Use overlap only as much as needed for context, then remove repeated text during merge.
- On `429`, lower concurrency and back off.
- On timeout or `5xx`, retry with exponential backoff.
- Keep per-segment status so failed segments can be rerun without restarting the whole job.

## MiMo ASR Helper

`scripts/transcribe_mimo_asr.py` is an optional helper for MiMo-compatible OpenAI-style chat completions. Use it only after:

- The user chooses MiMo/cloud ASR.
- The user provides credentials through environment variables for this run.
- Current MiMo official limits and input constraints have been checked.

Do not write keys to files or shell profiles. Do not print keys in logs.
