#!/usr/bin/env python3
"""kitty open-actions handler for rider:// links.

rider:///abs/path/File.cs:74 (or #L74) -> `rider --line 74 /abs/path/File.cs`.
Only rider:// links reach this script (see open-actions.conf); anything that
isn't an existing file with a line number is logged and ignored.
Every call is appended to ~/.cache/kitty-open-link.log.
"""
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from urllib.parse import unquote, urlsplit

RIDER_FALLBACK = os.path.expanduser("~/.local/share/JetBrains/Toolbox/scripts/rider")
LOG = os.path.expanduser("~/.cache/kitty-open-link.log")


def log(msg):
    try:
        with open(LOG, "a") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    except OSError:
        pass


def code_location(url):
    """Return (path, line) if url is rider://<existing file>:N, else None."""
    if not url.startswith("rider://"):
        return None
    parts = urlsplit(url)
    path, frag = unquote(parts.path), parts.fragment
    m = re.fullmatch(r"L?(\d+)", frag)
    if m:
        line = int(m.group(1))
    else:
        m = re.fullmatch(r"(.+?):(\d+)(?::\d+)?", path)
        if not m:
            return None
        path, line = m.group(1), int(m.group(2))
    return (path, line) if os.path.isfile(path) else None


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else ""
    loc = code_location(url)
    log(f"url={url!r} -> {loc}")
    if loc:
        rider = shutil.which("rider") or RIDER_FALLBACK
        try:
            r = subprocess.run([rider, "--line", str(loc[1]), loc[0]],
                               capture_output=True, text=True, timeout=30)
            log(f"  rider={rider} exit={r.returncode} out={r.stdout.strip()!r} err={r.stderr.strip()[-500:]!r}")
        except Exception as e:  # noqa: BLE001
            log(f"  rider={rider} failed: {e!r}")


if __name__ == "__main__":
    main()
