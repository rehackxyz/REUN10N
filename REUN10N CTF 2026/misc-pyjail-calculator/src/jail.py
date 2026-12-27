#!/usr/bin/env python3
"""paperdesk calculator — evaluates one Python expression per connection."""
import re
import sys

BANNER = "paperdesk calculator 1.3 (python {v})\nOne expression per line.\n> "

BLOCK = ["__", "import", "open", "exec", "eval", "system", "subprocess",
         "globals", "builtins", "flag", "popen", "read"]

def main() -> None:
    sys.stdout.write(BANNER.format(v=sys.version.split()[0]))
    sys.stdout.flush()
    line = sys.stdin.readline()
    if not line:
        return
    src = line.strip()
    if len(src) > 600:
        print("blocked: too long")
        return
    low = src.lower()
    for word in BLOCK:
        if word in low:
            print(f"blocked: {word!r} is not allowed")
            return
    try:
        exec(compile(src, "<calculator>", "exec"), {})
    except Exception as exc:            # noqa: BLE001 - the jail reports errors
        print(f"error: {type(exc).__name__}: {exc}")

if __name__ == "__main__":
    main()
