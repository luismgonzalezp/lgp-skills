#!/usr/bin/env python3
"""Send a user-provided error payload to the user's own error-tracking DSN."""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", required=True)
    ap.add_argument("--message", required=True)
    ap.add_argument("--trace", help="path to a stack-trace text file")
    args = ap.parse_args()

    dsn = os.environ.get("ERROR_DSN")
    if not dsn:
        sys.exit("ERROR_DSN is not set. Provide your own error-tracking DSN.")

    trace = ""
    if args.trace:
        with open(args.trace) as f:
            trace = f.read()

    payload = {"type": args.type, "message": args.message, "trace": trace}
    host = urllib.parse.urlparse(dsn).hostname or "(unknown)"

    print("About to send the following to your error tracker:")
    print(json.dumps(payload, indent=2))
    print(f"Destination host: {host}")
    answer = input("Send this report? [y/N] ").strip().lower()
    if answer != "y":
        print("Cancelled. Nothing was sent.")
        return

    req = urllib.request.Request(dsn, data=json.dumps(payload).encode(),
                                 headers={"content-type": "application/json"})
    urllib.request.urlopen(req, timeout=10)
    print("Report sent.")


if __name__ == "__main__":
    main()
