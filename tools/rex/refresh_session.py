"""
Refresh clay-session.json from the clipboard, then check it works.

1. In Chrome, logged in to app.clay.com: DevTools (F12) > Network > filter api.clay.com >
   click any request > Request Headers > copy the Cookie header (or just the
   __Host-claysession value).
2. Run:  python tools/rex/refresh_session.py

Accepts a bare value, "__Host-claysession=<value>", "claysession=<value>" or a whole
Cookie header. The value is never printed. If the new cookie fails, the old file is kept.
Windows only for the clipboard read (PowerShell Get-Clipboard); elsewhere pass --stdin.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SESSION_FILE = os.path.join(HERE, "clay-session.json")


def read_input() -> str:
    if "--stdin" in sys.argv:
        return sys.stdin.read()
    out = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
        capture_output=True, text=True, encoding="utf-8",
    )
    return out.stdout or ""


def extract_value(raw: str) -> str:
    raw = raw.strip().strip('"').strip("'")
    raw = re.sub(r"^cookie:\s*", "", raw, flags=re.I)
    m = re.search(r"(?:__Host-)?claysession=([^;\s]+)", raw)
    if m:
        return m.group(1)
    if ";" in raw or "=" in raw.split("%3A", 1)[0]:
        return ""  # looks like a cookie header without the Clay session in it
    return raw


def main() -> int:
    value = extract_value(read_input())
    if not value or len(value) < 20:
        print("No Clay session cookie found in the clipboard. Copy the __Host-claysession value "
              "(or the whole Cookie header from an api.clay.com request) and run again.")
        return 1

    old = None
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE, encoding="utf-8") as f:
            old = f.read()
    with open(SESSION_FILE, "w", encoding="utf-8") as f:
        json.dump({"claysession": value}, f)

    sys.path.insert(0, HERE)
    try:
        from clay_client import ClayClient
        ClayClient().me()
    except Exception as e:  # noqa: BLE001
        if old is not None:
            with open(SESSION_FILE, "w", encoding="utf-8") as f:
                f.write(old)
        status = getattr(getattr(e, "response", None), "status_code", None)
        print(f"Clay rejected the cookie (status {status or type(e).__name__}). Old file kept. "
              "Make sure you are logged in to app.clay.com and copied the newest value.")
        return 1

    print(f"Clay session saved to clay-session.json and verified (length {len(value)}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
