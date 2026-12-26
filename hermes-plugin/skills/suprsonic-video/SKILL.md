---
name: suprsonic-video
description: Watch, transcribe, subtitle or download a video from its link. Use when the user gives a YouTube, TikTok, Instagram, X, Facebook or other public video link and asks what happens in it, what is said or shown, for a summary, a transcript, subtitles, the file or its audio, or for the videos of a channel or playlist. Works where yt-dlp answers "Sign in to confirm you're not a bot".
version: 1.0.0
author: Suprsonic
license: MIT
compatibility: Requires the suprsonic MCP connection supplied by this Hermes plugin and SUPRSONIC_API_KEY in the active profile.
---

# Video from a link

Suprsonic fetches the video on its own servers, so nothing is installed here and this machine's address does not
matter. Every tool takes the link the user gave.

## Prerequisites

This plugin enabled and `SUPRSONIC_API_KEY` set in the active profile's `.env`. Without the key Hermes does not start
the `suprsonic` MCP server and the tools below are absent: tell the user a key is made at
https://suprsonic.ai/get-api-key?utm_source=hermes&utm_medium=skill (25 free credits). Never ask for the key in chat.

## Which tool

| The user wants | Tool | Credits |
| --- | --- | --- |
| What is said in a YouTube video or TikTok | `mcp__suprsonic__video_info` with `captions` (`original`, or a code such as `en`) | 1 |
| What is said, when there are no captions or on another site; who said it | `mcp__suprsonic__transcribe` with the link as `audio_url` | 3 for the first 10 minutes, then 1 per 2 |
| What is shown and said: a summary of a demo, slides, code, a moment | `mcp__suprsonic__video_watch` | 5 for up to 10 minutes |
| An SRT or VTT file | `mcp__suprsonic__subtitle` with the link as `audio_url` | 2 for the first 10 minutes, then 1 per 2 |
| The video file or its audio | `mcp__suprsonic__video_download` (`format`: `mp4`, `mp3`, `m4a`) | 3, audio 2 |
| The videos of a channel, playlist or account | `mcp__suprsonic__video_info` with `max_videos` | 1 |
| An ad's hook, script, pacing and scenes | `mcp__suprsonic__ad_breakdown` | 8 |

Start with the cheapest one that answers the question: captions before a transcription, and `video_watch` only when the
picture matters. A failed call is free.

## Examples

```json
{"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "captions": "original"}
```

```json
{"url": "https://www.youtube.com/watch?v=aircAruvnKk", "start_seconds": 120, "end_seconds": 300, "frames": 12}
```

## What to know

- `status: processing` means the video is still being fetched. Wait `retry_after_seconds` and send the same request
  again: waiting is free.
- `captions` can come back `null`; `captions_note` then names the languages the video has. Ask for one of those, or
  transcribe.
- `video_watch` covers 10 minutes a call. `next_start_seconds` is where the next part starts: continue only when the
  question needs it.
- The download link lasts an hour. Give it to the user, or fetch it to a file when they asked for one.
- Out of credits: the answer carries a payment link that needs no sign-in. Pass it on; do not retry.
- "Invalid key": ask the user to check `SUPRSONIC_API_KEY` in this profile.
- Public links only. Use it for videos the user may use.
