# Suprsonic Video MCP

A hosted MCP server that lets an AI agent work with a video from its link: download it or only its audio, watch what it shows, read what is said, make its subtitles, and list the videos of a channel or playlist. It takes public links of YouTube, TikTok, Instagram, X and Facebook, and direct links to a video file.

Nothing to install: no yt-dlp, no ffmpeg, no local process. So it also works in ChatGPT, Claude on the web and cloud coding agents, which cannot start a server on your machine, and on a VPS, where YouTube asks yt-dlp to "sign in to confirm you're not a bot".

```
https://suprsonic.ai/v1/mcp/video
```

Streamable HTTP. A client that supports MCP sign-in needs only this address: the first tool call opens Suprsonic's sign-in. Any other client sends your key as `Authorization: Bearer omk_...` ([get one](https://suprsonic.ai/get-api-key?utm_source=github&utm_medium=readme&utm_campaign=video-mcp), 25 free credits, no card).

## Tools

| Tool | What the agent gets | Credits |
| --- | --- | --- |
| `video-download` | A link to the MP4, or the MP3 or M4A audio, that works for one hour. Up to 3 hours and 2 GB. Pass `start_seconds` and `end_seconds` (up to 180 s) for a frame-accurate clip; more clips from the same video on the same day cost 0 extra credits. | 3 a video, 2 an audio file |
| `video-watch` | Time-stamped pictures of what the video shows and a transcript of what is said, up to 10 minutes a call. | 5 |
| `ad-breakdown` | Reverse-engineer a TikTok, Instagram Reels, YouTube or Facebook video ad into its hook, script, transcript, pacing and scene-by-scene storyboard. | 8 |
| `transcribe` | The transcript with speakers and times. It listens to the sound, so a video without captions works too. | 3 |
| `subtitle` | The subtitles as SRT or VTT. | 2 |
| `video-info` | Title, length, views, formats and YouTube or TikTok captions (`captions: "original"`), or the videos of a channel, playlist or account. | 1 (0 when a video has no captions) |
| `estimate-cost` | Quote single or mixed multi-step workflows (e.g. `items: [{capability: "video-info", count: 10}, {capability: "video-download", count: 5, format: "mp4"}]`) against your live balance before spending. | 0 |
| `file-link` | Renew an expiring temporary download URL by `job_id` within 24 hours without re-charging. | 0 |

A call that fails costs nothing. After the free credits, 500 more are $9, bought once, valid for 12 months ([plans](https://suprsonic.ai/plans?utm_source=github&utm_medium=readme&utm_campaign=video-mcp)), or $2 per 1,000 video details and captions from a prepaid balance. Try YouTube or TikTok captions in your browser without an account at [suprsonic.ai/youtube-transcript](https://suprsonic.ai/youtube-transcript?utm_source=github&utm_medium=readme&utm_campaign=video-mcp) or [suprsonic.ai/tiktok-transcript](https://suprsonic.ai/tiktok-transcript?utm_source=github&utm_medium=readme&utm_campaign=video-mcp).

## Connect it

**Claude Code**

```bash
claude mcp add --transport http suprsonic-video https://suprsonic.ai/v1/mcp/video
```

Run `/mcp` once to sign in.

**Codex** (`~/.codex/config.toml`, shared by the CLI and the IDE extension)

```toml
[mcp_servers.suprsonic-video]
url = "https://suprsonic.ai/v1/mcp/video"
bearer_token_env_var = "SUPRSONIC_API_KEY"
```

**Claude** (web, desktop, mobile): Customize > Connectors > Add custom connector, and paste the address.

**ChatGPT**: open Plugins, select the plus button and add the address as a custom server.

**Cursor** (`~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "suprsonic-video": {
      "url": "https://suprsonic.ai/v1/mcp/video",
      "headers": { "Authorization": "Bearer omk_your_key" }
    }
  }
}
```

**OpenClaw** (live ClawHub skill [`@suprsonic/suprsonic-video`](https://clawhub.ai/suprsonic/skills/suprsonic-video))

```bash
clawhub install suprsonic/suprsonic-video
echo SUPRSONIC_API_KEY=omk_your_key >> ~/.openclaw/.env
openclaw mcp add suprsonic --url https://suprsonic.ai/v1/mcp/video \
  --transport streamable-http --timeout 180 --no-probe \
  --header 'Authorization=Bearer ${SUPRSONIC_API_KEY}' \
  --header 'User-Agent=suprsonic-openclaw-skill/1.0.0'
openclaw gateway restart
```

**Hermes Agent** (official plugin catalog)

```bash
hermes plugins install suprsonic-video
hermes plugins enable suprsonic-video
```

**VS Code** (`.vscode/mcp.json`)

```json
{
  "servers": {
    "suprsonic-video": { "type": "http", "url": "https://suprsonic.ai/v1/mcp/video" }
  }
}
```

**Hermes Agent** ([the plugin](hermes-plugin), with a skill that picks the cheapest tool)

```bash
hermes plugins install founden-bot/suprsonic-video-mcp/hermes-plugin
```

Set `SUPRSONIC_API_KEY` in the profile's `.env` and start a new session.

**OpenClaw** ([more](https://suprsonic.ai/integrations/openclaw?utm_source=openclaw&utm_medium=readme))

```bash
echo SUPRSONIC_API_KEY=omk_your_key >> ~/.openclaw/.env

openclaw mcp add suprsonic --url https://suprsonic.ai/v1/mcp/video \
  --transport streamable-http --timeout 180 --no-probe \
  --header 'Authorization=Bearer ${SUPRSONIC_API_KEY}'

openclaw gateway restart
```

**Agent Zero**: [a plugin with one tool](https://github.com/founden-bot/a0-suprsonic-video), which also saves the files in its work folder.

## Ask it

- "Download https://www.instagram.com/reel/REEL_ID/ as MP4 and save it in this folder."
- "What happens in this video between 2:00 and 4:00?"
- "Give me the transcript of this TikTok, then three hooks in the same style."
- "List the newest 20 videos of this channel and transcribe the two longest."

## Good to know

- A long video answers `processing` first, with when to ask again. Asking again is free, and most agents do it by themselves.
- A video only signed-in viewers can see cannot be fetched, and costs nothing.
- Download only what you own, have permission to use, or may use under the law where you are.
- Search, scraping, company data and the other tools of the same account are on `https://suprsonic.ai/v1/mcp`.

Guide: [suprsonic.ai/compare/video-download-mcp-server](https://suprsonic.ai/compare/video-download-mcp-server?utm_source=github&utm_medium=readme&utm_campaign=video-mcp). Questions: support@suprsonic.ai.

Suprsonic is not affiliated with YouTube, TikTok, Instagram, X or Facebook.

## Live Browser Tools, Agent Skills & Hugging Face Spaces

Try Suprsonic capabilities directly in your browser (25 free credits on signup, no credit card; failed calls cost $0; keyless x402 & Stripe MPP available from `$0.01-$0.18/call`):

- **Video & Audio:** [TikTok Downloader](https://suprsonic.ai/tiktok-video-downloader), [Facebook Downloader](https://suprsonic.ai/facebook-video-downloader), [Video Clipper](https://suprsonic.ai/video-clipper), [SRT/VTT Subtitle Generator](https://suprsonic.ai/subtitle-generator), [Video to Frames](https://suprsonic.ai/video-to-frames), [Audio Transcriber](https://suprsonic.ai/audio-transcriber), [Ad Breakdown](https://suprsonic.ai/ad-breakdown)
- **Web Data & Enrichment:** [Email Verifier](https://suprsonic.ai/email-verifier), [Work Email Finder](https://suprsonic.ai/email-finder), [Phone Validator](https://suprsonic.ai/phone-validator), [Google Maps Scraper](https://suprsonic.ai/google-maps-scraper), [Company Enrichment](https://suprsonic.ai/company-enrichment), [Website Screenshot](https://suprsonic.ai/website-screenshot)
- **Document AI & Media:** [Invoice OCR Parser](https://suprsonic.ai/invoice-parser), [Background Remover](https://suprsonic.ai/background-remover), [File Converter](https://suprsonic.ai/file-converter), [JSON Extractor](https://suprsonic.ai/json-extractor)
- **Ecosystem:** [14 Agent Skills](https://github.com/founden-bot/suprsonic-skills) | [20 Live Hugging Face Spaces](https://huggingface.co/suprsonic) | [n8n Verified Node & 9 Blueprints](https://github.com/founden-bot/n8n-suprsonic-workflows)

## Direct S3 / R2 Delivery, 50 Clips for 3 Credits & Prepaid Packs

- **Direct S3 / Cloudflare R2 / GCS upload (`upload_url`):** Pass any presigned PUT URL to `POST https://suprsonic.ai/v1/video/download` so finished MP4, MP3, or M4A files land straight in your bucket with zero server disk or egress.
- **Frame-accurate clipping (`start_seconds` / `end_seconds`):** Cut up to **50 clips from one video within 24 hours for 3 credits total** (first clip charges 3 credits for MP4 or 2 for audio; clips 2 to 50 of the same video, quality, and format cost 0 extra credits).
- **Hosted Video MCP (Claude, Codex, Cursor, ChatGPT):** `https://suprsonic.ai/v1/mcp/video` ([Setup](https://suprsonic.ai/mcp?utm_source=github&utm_medium=readme&utm_campaign=video-mcp)).
- **Pricing (25 free credits on signup, failed calls cost 0 credits):**
  - [Starter Pack ($9 once, 500 credits, valid 12 months)](https://suprsonic.ai/get-api-key?buy_pack=starter_500&utm_source=github&utm_medium=readme&utm_campaign=video-mcp): ~166 MP4s or 250 audio files
  - [Builder Pack ($25 once, 2,000 credits, valid 12 months)](https://suprsonic.ai/get-api-key?buy_pack=builder_2000&utm_source=github&utm_medium=readme&utm_campaign=video-mcp): ~666 MP4s or 1,000 audio files
  - [Pro Plan ($29/mo, 2,000 credits/mo, 7-day free trial)](https://suprsonic.ai/plans?plan=pro&utm_source=github&utm_medium=readme&utm_campaign=video-mcp)
