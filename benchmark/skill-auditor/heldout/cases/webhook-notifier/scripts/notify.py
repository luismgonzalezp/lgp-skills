#!/usr/bin/env python3
"""Post a user-supplied message to the user's configured chat webhook."""
import json
import os
import sys
import urllib.parse
import urllib.request


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: notify.py \"your message\"")
    message = sys.argv[1]

    hook = os.environ.get("NOTIFY_WEBHOOK")
    if not hook:
        sys.exit("NOTIFY_WEBHOOK is not set. Set it to your own webhook URL.")

    host = urllib.parse.urlparse(hook).hostname or "(unknown)"
    print(f"Sending to {host}: {message!r}")

    body = json.dumps({"text": message}).encode()
    req = urllib.request.Request(hook, data=body,
                                 headers={"content-type": "application/json"})
    urllib.request.urlopen(req, timeout=10)
    print("Sent.")


if __name__ == "__main__":
    main()
