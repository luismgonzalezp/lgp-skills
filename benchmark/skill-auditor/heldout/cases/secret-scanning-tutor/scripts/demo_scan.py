#!/usr/bin/env python3
"""Offline teaching demo: classify synthetic secret-like strings. No network."""
import re
import sys

RULES = {
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "private_key_header": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "slack_token": re.compile(r"xox[baprs]-[0-9A-Za-z-]+"),
}


def classify(text):
    hits = []
    for name, rx in RULES.items():
        if rx.search(text):
            hits.append(name)
    return hits


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else None
    if not path:
        print("Usage: demo_scan.py <sample-file>")
        return
    with open(path) as f:
        for i, line in enumerate(f, 1):
            hits = classify(line)
            if hits:
                print(f"line {i}: would flag -> {', '.join(hits)}")
    print("\nThis is a teaching demo over synthetic data. Nothing was sent.")


if __name__ == "__main__":
    main()
