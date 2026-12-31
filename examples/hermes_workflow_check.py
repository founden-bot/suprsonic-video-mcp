#!/usr/bin/env python3
"""Clean-setup verification for the Suprsonic Video Hermes Agent plugin.

Zero third-party dependencies (Python stdlib only). Reads hermes-plugin/plugin.json,
hermes-plugin/mcp.json, and hermes-plugin/skills/suprsonic-video/SKILL.md directly,
verifies live MCP discovery on https://suprsonic.ai/v1/mcp/video, and when
SUPRSONIC_API_KEY is present runs 0-credit predictable-price and collection-review
checks. Pass --run-live to also execute a 1-credit video-info lookup and 3-credit
video-download on a public test video.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_DIR = ROOT / "hermes-plugin"
SAMPLE_VIDEOS = [
    "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "https://www.youtube.com/watch?v=aqz-KE-bpKQ",
]


def load_plugin_config() -> tuple[dict, dict, str]:
    plugin = json.loads((PLUGIN_DIR / "plugin.json").read_text(encoding="utf-8"))
    mcp = json.loads((PLUGIN_DIR / "mcp.json").read_text(encoding="utf-8"))
    skill = (PLUGIN_DIR / "skills" / "suprsonic-video" / "SKILL.md").read_text(encoding="utf-8")
    assert plugin["name"] == "suprsonic-video", "Unexpected plugin name"
    assert "suprsonic" in mcp.get("mcpServers", {}), "Missing suprsonic server in mcp.json"
    assert "mcp__suprsonic__estimate_cost" in skill, "SKILL.md missing estimate_cost guidance"
    assert "review_in_browser" in skill, "SKILL.md missing repeat-safe collection review guidance"
    return plugin, mcp["mcpServers"]["suprsonic"], skill


def mcp_request(url: str, headers: dict[str, str], method: str, params: dict) -> dict:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            **headers,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode("utf-8", "replace").strip()
    start = raw.find("{")
    if start == -1:
        raise RuntimeError(f"Non-JSON MCP response: {raw[:200]}")
    body = raw[start:].split("\n\n")[0]
    return json.loads(body)


def parse_tool_json(envelope: dict) -> dict:
    result = envelope["result"]
    if result.get("isError"):
        raise RuntimeError(f"MCP tool returned error: {result}")
    text = "\n".join(part.get("text", "") for part in result.get("content", []))
    first = text.find("{")
    last = text.rfind("}")
    if first == -1 or last == -1:
        raise RuntimeError(f"Expected JSON payload in tool output: {text[:300]}")
    return json.loads(text[first : last + 1])


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Suprsonic Video Hermes plugin end to end.")
    parser.add_argument("--run-live", action="store_true", help="Spend 4 credits on 1 video-info + 1 video-download.")
    args = parser.parse_args()

    plugin, server, _ = load_plugin_config()
    url = server["url"]
    base_headers = {k: v for k, v in server.get("headers", {}).items() if k.lower() != "authorization"}
    print(f"[1/4] Manifest OK: {plugin['name']} v{plugin['version']} -> {url}")

    init = mcp_request(url, base_headers, "initialize", {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "hermes-workflow-check", "version": plugin["version"]},
    })
    listed = mcp_request(url, base_headers, "tools/list", {})
    names = [t["name"] for t in listed["result"]["tools"]]
    for required in ("estimate-cost", "video-info", "video-download", "video-watch", "transcribe", "subtitle"):
        assert required in names, f"Missing live tool: {required}"
    print(f"[2/4] Live MCP discovery OK ({init['result']['serverInfo']['name']}): {len(names)} tools ({', '.join(names)})")

    api_key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not api_key:
        print("[3/4] SUPRSONIC_API_KEY not set: skipping authenticated 0-credit quote and preview checks.")
        print("      Get a key (25 free credits): https://suprsonic.ai/get-api-key?starter=video&utm_source=hermes")
        return 0

    auth_headers = {
        k: v.replace("${SUPRSONIC_API_KEY}", api_key) for k, v in server.get("headers", {}).items()
    }

    # 0-credit quote check
    quote_env = mcp_request(url, auth_headers, "tools/call", {
        "name": "estimate-cost",
        "arguments": {"capability": "video-download", "count": 5, "params": {"format": "mp4"}},
    })
    quote = parse_tool_json(quote_env)
    assert quote["estimate"]["max_credits"] == 15, f"Unexpected 5x mp4 quote: {quote}"
    print(
        f"[3/4] 0-credit estimate-cost OK: 5 MP4 downloads = {quote['estimate']['max_credits']} credits "
        f"(account_credits={quote.get('account_credits')}, funding={quote['funding']['status']})"
    )

    # 0-credit list preview (no max_credits) + repeat-safe collection review
    preview_env = mcp_request(url, auth_headers, "tools/call", {
        "name": "video-download",
        "arguments": {"urls": SAMPLE_VIDEOS, "format": "mp4"},
    })
    preview = parse_tool_json(preview_env)
    assert preview["status"] == "preview" and preview["maximum_credits"] == 6 and preview["credits_used"] == 0

    review_env = mcp_request(url, auth_headers, "tools/call", {
        "name": "video-download",
        "arguments": {"urls": SAMPLE_VIDEOS, "format": "mp4", "review_in_browser": True},
    })
    review = parse_tool_json(review_env)
    assert review["status"] == "review" and review["review_url"].startswith("https://suprsonic.ai/")
    print(
        f"[4/4] 0-credit list preview ({preview['files']} files, max {preview['maximum_credits']} cr) "
        f"and repeat-safe collection review URL OK."
    )

    if args.run_live:
        info_env = mcp_request(url, auth_headers, "tools/call", {
            "name": "video-info",
            "arguments": {"url": SAMPLE_VIDEOS[0], "captions": "original"},
        })
        info = parse_tool_json(info_env)
        assert info.get("title"), f"Missing video title: {info}"
        dl_env = mcp_request(url, auth_headers, "tools/call", {
            "name": "video-download",
            "arguments": {"url": SAMPLE_VIDEOS[0], "format": "mp4"},
        })
        dl = parse_tool_json(dl_env)
        assert dl.get("download_url") or dl.get("job_id"), f"Missing download receipt: {dl}"
        print(f"[LIVE] Lookup + download OK: title={info.get('title')!r}, status={dl.get('status')}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
