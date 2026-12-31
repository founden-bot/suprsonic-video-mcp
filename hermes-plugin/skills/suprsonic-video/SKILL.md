---
name: suprsonic-video
description: Inspect, price, watch, transcribe, subtitle, or download public videos and playlists from a link. Use when the user gives a YouTube, TikTok, Instagram, X, Facebook, or direct media link and wants metadata, captions, channel listings, a cost estimate before spending, a summary, transcript, subtitles, clips, or MP4/audio downloads. Works on VPS and cloud hosts where yt-dlp is blocked.
version: 1.1.0
author: Suprsonic
license: MIT
compatibility: Requires the suprsonic MCP connection supplied by this Hermes plugin and SUPRSONIC_API_KEY in the active profile.
---

# Video Lookup, Cost Quote, and Download Workflow

Suprsonic fetches media on its own servers, so no local yt-dlp or FFmpeg install is required and server IP blocks do not apply.

## Prerequisites

Enable this plugin and set `SUPRSONIC_API_KEY` in the active profile's `.env`. Without the key Hermes does not start the `suprsonic` MCP server and none of the tools below are loaded. If the user needs a key, direct them to https://suprsonic.ai/get-api-key?starter=video&utm_source=hermes&utm_medium=skill (25 free credits on email confirmation; never ask the user to paste keys in chat).

## Tools

| Goal | Tool | Credits |
| --- | --- | --- |
| Check exact cost and balance before spending (single tool or mixed workflow) | `mcp__suprsonic__estimate_cost` | 0 (free) |
| Inspect one video's metadata/captions, or list a channel/playlist (`max_videos`) | `mcp__suprsonic__video_info` | 1 |
| Download a video, clip, audio file, capped batch (`urls` + `max_credits`), or open a repeat-safe collection review (`review_in_browser=true`) | `mcp__suprsonic__video_download` (`mp4`, `mp3`, `m4a`) | 3 (MP4), 2 (audio), 0 (preview/review) |
| Watch what is shown and said (timestamped frames + transcript, up to 10 min/call) | `mcp__suprsonic__video_watch` | 5 |
| Transcribe with speakers and timestamps (works without captions) | `mcp__suprsonic__transcribe` (`audio_url`) | 3 first 10 min, then 1 per 2 min |
| Generate SRT or VTT subtitles | `mcp__suprsonic__subtitle` (`audio_url`) | 2 first 10 min, then 1 per 2 min |
| Reverse-engineer a video ad's hook, script, pacing, and scenes | `mcp__suprsonic__ad_breakdown` | 8 |
| Turn a local file on the user's computer into a temporary link for video/audio tools | `mcp__suprsonic__file_link` | 0 (free) |

Failed calls always cost 0 credits.

## Standard Workflow: Lookups -> Quote -> Selective Download

When a user asks to inspect multiple links, a playlist, or a channel and save selected files:

1. **Inspect first (1 credit each):** Use `mcp__suprsonic__video_info` (`max_videos` for a channel or playlist, or `captions: "original"` to check spoken content) to filter down to only the videos worth downloading.
2. **Quote before spending (0 credits):**
   - For a planned mix of lookups and files (for example, 10 lookups + 5 MP4 downloads = 25 credits), call `mcp__suprsonic__estimate_cost` before starting paid work.
   - For a concrete list of download URLs, call `mcp__suprsonic__video_download` with `urls` and **no `max_credits`** for a free deduplicated preview showing `maximum_credits` and remaining balance.
   - Share the total credits, current balance, and `review_url` if the account is short (one $9 Starter Pack adds 500 credits, valid 12 months, no subscription). Wait for user approval before spending.
3. **Deliver files safely:**
   - **Small in-chat batch:** Call `mcp__suprsonic__video_download` with `urls`, `format`, and the user-approved `max_credits` ceiling. Resume pending items with the returned `list_id` and `offset` (reuses starts with no duplicate charges).
   - **Larger or recurring collections (repeat-safe):** Call `mcp__suprsonic__video_download` with `url` (channel/playlist/profile) or `urls` plus `format` and `review_in_browser: true` (omit `max_credits`, `offset`, `list_id`). Give the user the returned `review_url`: Suprsonic's collection importer automatically matches and skips previously delivered URLs on repeat runs, shows the exact ceiling for only the new files, and finishes in the background after the Hermes session closes.

## Examples

Free preview of a mixed workflow (10 lookups + 5 MP4 files = 25 credits):

```json
{
  "items": [
    {"capability": "video-info", "count": 10},
    {"capability": "video-download", "count": 5, "params": {"format": "mp4"}}
  ]
}
```

Inspect captions on a single video (1 credit):

```json
{"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "captions": "original"}
```

Prepare a repeat-safe collection review (0 credits; skips prior deliveries on Suprsonic):

```json
{
  "urls": [
    "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "https://www.youtube.com/watch?v=aqz-KE-bpKQ"
  ],
  "format": "mp4",
  "review_in_browser": true
}
```

## Operational Notes

- `status: "processing"` means Suprsonic is still fetching the file. Wait `retry_after_seconds` and retry with the returned `job_id` or `source_job_id`: polling is free.
- Download links expire after 1 hour; use the returned `job_id` to renew a paid link for up to 7 days at 0 extra credits.
- `captions` may be `null`; check `captions_note` for available languages or fall back to `mcp__suprsonic__transcribe`.
- `video_watch` covers 10 minutes per call; use `next_start_seconds` only when the user's question needs more.
- Out of credits: share the returned payment or `review_url` directly; do not retry until funded.
- Invalid key: ask the user to verify `SUPRSONIC_API_KEY` in their active Hermes profile `.env`.
- Public links only. Use only for videos the user has permission to access.
