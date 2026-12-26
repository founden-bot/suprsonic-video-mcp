# Suprsonic Video for Hermes Agent

<img src="assets/suprsonic-icon.png" alt="Suprsonic" width="64">

Give Hermes a video's link and it can watch it, read what is said, make subtitles or fetch the file: YouTube, TikTok,
Instagram, X, Facebook and most other public video pages. The work happens on Suprsonic's servers, so it also works on a
VPS or in a container, where YouTube answers yt-dlp with "Sign in to confirm you're not a bot".

One MCP connection and one skill. No Python code, no local server, no dependencies, no yt-dlp or FFmpeg.

## Install

```bash
hermes plugins install founden-bot/suprsonic-video-mcp/hermes-plugin
```

Set your key in the active profile's `.env` ([get one](https://suprsonic.ai/get-api-key?utm_source=hermes&utm_medium=readme), 25 free credits):

```bash
SUPRSONIC_API_KEY=omk_...
```

Start a new session. Without the key Hermes does not start the `suprsonic` MCP server, so the plugin adds no tools.

Then ask, for example:

- "What does she show on screen between minute 2 and 5 of https://www.youtube.com/watch?v=aircAruvnKk?"
- "Give me the transcript of this TikTok with times."
- "List the last 20 videos of this channel and summarize the three about pricing."

## Tools

| Hermes tool | Use | Credits |
| --- | --- | --- |
| `mcp__suprsonic__video_info` | A video's details and captions, or the videos of a channel, playlist or account | 1 |
| `mcp__suprsonic__video_watch` | Time-stamped pictures of what is shown and a transcript of what is said, 10 minutes a call | 5 |
| `mcp__suprsonic__transcribe` | A transcript with speakers and times, also of a video without captions | 3 for the first 10 minutes, then 1 per 2 |
| `mcp__suprsonic__subtitle` | SRT or VTT | 2 for the first 10 minutes, then 1 per 2 |
| `mcp__suprsonic__video_download` | A download link for the video, a part of it or its audio | 3, audio 2 |
| `mcp__suprsonic__ad_breakdown` | A video ad's hook, script, pacing and scenes | 8 |

A failed call is free. After the free credits: 500 credits are $9 once and do not expire, or a monthly plan
([prices](https://suprsonic.ai/plans?utm_source=hermes&utm_medium=readme)).

## What a user should know

- Requests go to `https://suprsonic.ai/v1/mcp/video`: the video links and options the agent picks. Suprsonic fetches
  the video, and speech is transcribed by its speech providers. [Privacy](https://suprsonic.ai/privacy).
- Each request sends `Authorization: Bearer $SUPRSONIC_API_KEY` and `User-Agent: suprsonic-hermes-plugin/1.0.0`. The key
  comes from the profile through Hermes; the plugin reads no files.
- Calls spend credits, as in the table.
- No shell commands, local files, background processes, telemetry or self-updater.
- It is for public videos you have the right to use. Private or signed-in videos do not work.

## Turn it off

```bash
hermes plugins disable suprsonic-video
```

or remove `SUPRSONIC_API_KEY` from the profile.

## License

MIT. Made by [Suprsonic](https://suprsonic.ai). Questions: support@suprsonic.ai, or an issue here.
