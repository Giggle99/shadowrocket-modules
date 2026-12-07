#!/usr/bin/env python3
"""Fetch the upstream YouTube module, re-apply local patches, write output.

Patches vs upstream (akiralereal/shadowrocket-toolkit dist/youtube.module):
  1. Extend the response script's endpoint coverage with log_event + config.
  2. Insert Maasea's request-side scripts (initplayback + log_event).
  3. Mark the module name/desc as the patched edition.

Fails loudly (exit 1, no output written) if the upstream layout changed so
much that a patch anchor is missing -- a stale/broken module is never
published silently.
"""
import re
import sys
import urllib.request
from pathlib import Path

UPSTREAM = (
    "https://raw.githubusercontent.com/akiralereal/shadowrocket-toolkit"
    "/main/dist/youtube.module"
)
OUT = Path(__file__).with_name("youtube-enhanced.module")

NAME_LINE = "#!name=iFansClub - Youtube（改进版）"
DESC_LINE = (
    "#!desc=自动同步上游 akiralereal 版并重打补丁："
    "响应脚本补 log_event/config 接口 + Maasea 请求侧脚本（initplayback/log_event）"
)
ADD_ENDPOINTS = ["log_event", "config"]

REQUEST_LINES = [
    r'youtube_request_init=type=http-request,pattern=^https?:\/\/[\w-]+\.googlevideo\.com\/initplayback.+&ack.*,requires-body=1,binary-body-mode=1,max-size=0,script-path=https://raw.githubusercontent.com/Maasea/sgmodule/master/Script/Youtube/youtube.request.js,argument="{"captionLang":"off"}"',
    r'youtube_request_log=type=http-request,pattern=^https:\/\/youtubei\.googleapis\.com\/youtubei\/v1\/log_event,requires-body=1,binary-body-mode=1,max-size=0,script-path=https://raw.githubusercontent.com/Maasea/sgmodule/master/Script/Youtube/youtube.request.js',
]


def fail(msg):
    print(f"patch.py: ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def main():
    req = urllib.request.Request(UPSTREAM, headers={"User-Agent": "module-sync"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8")

    lines = text.splitlines()

    # --- locate the response script line ---------------------------------
    resp_idx = None
    for i, ln in enumerate(lines):
        if "type=http-response" in ln and "youtubei" in ln:
            resp_idx = i
            break
    if resp_idx is None:
        fail("response script line not found; upstream layout changed")

    # --- patch 1: extend endpoint coverage -------------------------------
    line = lines[resp_idx]
    m = re.search(r"/v1/\(\?:([^)]*)\)", line)
    if not m:
        fail("endpoint group not found in response pattern; upstream changed")
    endpoints = m.group(1).split("|")
    for ep in ADD_ENDPOINTS:
        if ep not in endpoints:
            endpoints.append(ep)
    lines[resp_idx] = (
        line[: m.start()] + "/v1/(?:" + "|".join(endpoints) + ")" + line[m.end():]
    )

    # --- patch 2: insert request-side scripts ----------------------------
    joined = "\n".join(lines)
    if "youtube.request.js" not in joined:
        lines[resp_idx + 1 : resp_idx + 1] = [""] + REQUEST_LINES
    text = "\n".join(lines) + "\n"

    # --- patch 3: name / desc --------------------------------------------
    if re.search(r"(?m)^#!name=.*$", text):
        text = re.sub(r"(?m)^#!name=.*$", NAME_LINE, text, count=1)
    else:
        text = NAME_LINE + "\n" + text
    if re.search(r"(?m)^#!desc=.*$", text):
        text = re.sub(r"(?m)^#!desc=.*$", DESC_LINE, text, count=1)
    else:
        text = text.replace(NAME_LINE, NAME_LINE + "\n" + DESC_LINE, 1)

    # --- sanity checks ----------------------------------------------------
    for marker in ("log_event", "initplayback", "[Rule]", "[URL Rewrite]",
                   "[Script]", "[MITM]", "youtube-response.js"):
        if marker not in text:
            fail(f"sanity check failed: {marker!r} missing from output")

    if OUT.exists() and OUT.read_text(encoding="utf-8") == text:
        print("patch.py: output unchanged")
        return
    OUT.write_text(text, encoding="utf-8")
    print(f"patch.py: wrote {OUT.name} ({len(text)} bytes)")


if __name__ == "__main__":
    main()
