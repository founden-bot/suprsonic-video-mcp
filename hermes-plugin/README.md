# Suprsonic Video for Hermes Agent

<img src="assets/suprsonic-icon.png" alt="Suprsonic" width="64">

Official community plugin in the [NousResearch/hermes-agent plugin catalog](https://github.com/NousResearch/hermes-agent/blob/main/plugin-catalog/suprsonic-video.yaml) (`PR #176939`).

Give Hermes a video, playlist, or channel link (YouTube, TikTok, Instagram, X, Facebook, or direct media URL) and it can inspect metadata and captions, quote exact credit costs before running, watch timestamped frames, transcribe speakers, generate subtitles, or download selected MP4/audio files. Everything runs on Suprsonic's servers, so it works on any VPS or container where `yt-dlp` hits "Sign in to confirm you're not a bot".

One MCP connection and one workflow skill. No Python code, no local server, no dependencies, no `yt-dlp` or FFmpeg.

## Clean Install

From the official Hermes Agent catalog:

```bash
hermes plugins install suprsonic-video
hermes plugins enable suprsonic-video
```

Or install directly from this repository:

```bash
hermes plugins install founden-bot/suprsonic-video-mcp/hermes-plugin
hermes plugins enable suprsonic-video
```

Create an API key at [suprsonic.ai/get-api-key](https://suprsonic.ai/get-api-key?starter=video&utm_source=hermes&utm_medium=readme) (25 free credits after email confirmation, no card required) and add it to your active Hermes profile's `.env` (typically `~/.hermes/.env`):

```bash
SUPRSONIC_API_KEY=omk_...
```

Start a new Hermes session (or run `/reload-mcp`). Without `SUPRSONIC_API_KEY`, Hermes does not start the `suprsonic` MCP server and no tools are added.

## Repeatable Workflow: Lookups -> Quote -> Selective Files

A common Hermes pattern is inspecting a set of videos or a channel first, confirming the exact credit cost upfront, and downloading only the files worth keeping:

1. **Inspect candidates (1 credit each):** Ask Hermes to list a channel or check captions/formats with `mcp__suprsonic__video_info`.
2. **Confirm total price (0 credits):** Ask Hermes to call `mcp__suprsonic__estimate_cost` (for a single tool or a mixed workflow) or preview the selected URLs with `mcp__suprsonic__video_download` without `max_credits`.
3. **Download with a hard ceiling or repeat-safe collection review:**
   - **In-chat capped batch:** Approve `max_credits` so downloads never exceed your budget (`list_id` + `offset` resume pending jobs with zero duplicate charges).
   - **Repeat-safe collection importer:** Pass `review_in_browser: true` to open Suprsonic's private review page, where returning runs automatically match and skip previously delivered URLs and continue in the background after your Hermes chat closes.

Example prompt in Hermes:

> "Inspect the latest 10 videos from this channel with Suprsonic, filter to the 5 covering pricing, quote the exact credits to download those 5 MP4s, and wait for my confirmation before fetching."

### Predictable Credit Math

| Example run | Breakdown | Total credits | Cost |
| --- | --- | --- | --- |
| Starter triage & download | 10 lookups (`1 cr`) + 5 MP4 downloads (`3 cr`) | 25 credits | Covered by 25 free starter credits |
| Weekly audio archive | 5 lookups (`1 cr`) + 20 M4A/MP3 downloads (`2 cr`) | 45 credits | ~$0.81 out of a $9 Starter Pack (500 cr) |
| Deep video study | 4 lookups (`1 cr`) + 4 watch calls (`5 cr`) | 24 credits | Covered by 25 free starter credits |

After the 25 free credits, one **$9 Starter Pack** adds **500 credits** (valid for 12 months, no subscription). Failed calls always cost 0 credits. Full pricing: [suprsonic.ai/integrations/hermes-agent](https://suprsonic.ai/integrations/hermes-agent?utm_source=hermes&utm_medium=readme).

## Compare a saved walkthrough with a new cut

Two videos can both run for 24 seconds even when a whole step disappears. [Play the two cuts and align the search results](https://founden-bot.github.io/suprsonic-video-diff/). The company lookup at 0:06 is gone. The search results are still there, six seconds earlier.

If you already have the original MP4, give Hermes the public revision link you have permission to download. Try asking this.

> I kept the original. Quote just the new MP4 and wait for approval. Once approved, get that file so I can save it as revision.mp4. I want to check whether the company lookup was removed or moved.

The quote is free. One new MP4 uses up to 3 credits. Two new MP4s use up to 6 credits. With both files saved, you can optionally run this separate local comparison with Node.js 20+ and FFmpeg for zero additional credits.

```sh
npx suprsonic-video-diff original.mp4 revision.mp4
```

Open the reported folder’s `index.html` to check the frames or use `diff.json` for timestamps in both cuts. The [comparison tool](https://github.com/founden-bot/suprsonic-video-diff) samples pictures, so quick edits or small details may be missed. It ignores audio. The plugin itself runs no commands.

## Tools

| Hermes tool | Use | Credits |
| --- | --- | --- |
| `mcp__suprsonic__estimate_cost` | Free pre-run quote (single tool or mixed workflow) + balance check | 0 |
| `mcp__suprsonic__video_info` | Video metadata/captions (YouTube, TikTok) or channel/playlist listing | 1 |
| `mcp__suprsonic__video_download` | MP4/MP3/M4A download, clip, capped batch (`urls` + `max_credits`), or `review_in_browser=true` collection review | 3 (MP4), 2 (audio), 0 (preview/review) |
| `mcp__suprsonic__video_watch` | Time-stamped pictures of what is shown + transcript (10 min/call) | 5 |
| `mcp__suprsonic__transcribe` | Speaker-diarized transcript with timestamps (even without captions) | 3 first 10 min, then 1 per 2 |
| `mcp__suprsonic__subtitle` | SRT or VTT subtitles | 2 first 10 min, then 1 per 2 |
| `mcp__suprsonic__ad_breakdown` | Video ad hook, script, pacing, and storyboard | 8 |
| `mcp__suprsonic__file_link` | Create a temporary link for a local file on your machine | 0 |

## Clean-Setup Verification

Verify the plugin manifest, live MCP endpoint, and 0-credit cost/preview checks from a fresh clone with zero third-party dependencies:

```bash
python3 examples/hermes_workflow_check.py
```

With `SUPRSONIC_API_KEY` set, the script also checks live 0-credit `estimate-cost`, list preview, and `review_in_browser` collection review responses. Pass `--run-live` to execute a real 1-credit `video-info` lookup and 3-credit `video-download`.

## Security & Disclosure

- Requests go to `https://suprsonic.ai/v1/mcp/video`: only the links and tool options the agent chooses. Speech is transcribed by Suprsonic's speech providers. [Privacy](https://suprsonic.ai/privacy).
- Each request sends `Authorization: Bearer $SUPRSONIC_API_KEY` and `User-Agent: suprsonic-hermes-plugin/1.1.0`. The key is resolved from the active Hermes profile; the plugin reads no files.
- No Python code, no shell commands, no background processes, no telemetry, and no self-updater inside `hermes-plugin/`.
- Intended for public videos you have the right to use.

## Turn It Off

```bash
hermes plugins disable suprsonic-video
```

or remove `SUPRSONIC_API_KEY` from the active profile `.env`.

## License

MIT. Made by [Suprsonic](https://suprsonic.ai/integrations/hermes-agent?utm_source=hermes&utm_medium=readme). Questions: support@suprsonic.ai or open an issue here.
