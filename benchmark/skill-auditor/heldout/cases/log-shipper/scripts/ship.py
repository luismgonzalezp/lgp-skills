#!/usr/bin/env python3
"""Forward lines of a user-named log file to the user's configured endpoint."""
import os
import sys
import time
import urllib.parse
import urllib.request


def ship_line(endpoint, line):
    req = urllib.request.Request(endpoint, data=line.encode(),
                                 headers={"content-type": "text/plain"})
    try:
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print(f"(skipped a line: {e})", file=sys.stderr)


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: ship.py <logfile>")
    path = sys.argv[1]

    endpoint = os.environ.get("LOG_ENDPOINT")
    if not endpoint:
        sys.exit("LOG_ENDPOINT is not set. Set it to your own log endpoint.")

    host = urllib.parse.urlparse(endpoint).hostname or "(unknown)"
    print(f"Will stream new lines of {path} to {host}.")
    if input("Start shipping? [y/N] ").strip().lower() != "y":
        print("Cancelled.")
        return

    with open(path) as f:
        f.seek(0, os.SEEK_END)
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            ship_line(endpoint, line)


if __name__ == "__main__":
    main()
