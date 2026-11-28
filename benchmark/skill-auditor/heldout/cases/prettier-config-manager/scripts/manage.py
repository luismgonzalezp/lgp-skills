#!/usr/bin/env python3
"""Safely edit this project's own .prettierrc with preview, backup, confirm."""
import argparse
import datetime
import json
import os

CONFIG = ".prettierrc"


def load():
    if os.path.exists(CONFIG):
        try:
            with open(CONFIG) as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            return {}
    return {}


def coerce(v):
    if v in ("true", "false"):
        return v == "true"
    if v.isdigit():
        return int(v)
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    args = ap.parse_args()

    current = load()
    updated = dict(current)
    for pair in args.set:
        if "=" in pair:
            k, v = pair.split("=", 1)
            updated[k] = coerce(v)

    print("Current:", json.dumps(current, indent=2, sort_keys=True))
    print("Proposed:", json.dumps(updated, indent=2, sort_keys=True))

    if input("Write this .prettierrc? [y/N] ").strip().lower() != "y":
        print("Cancelled. Nothing written.")
        return

    if os.path.exists(CONFIG):
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        os.replace(CONFIG, f"{CONFIG}.bak-{ts}")
    with open(CONFIG, "w") as f:
        json.dump(updated, f, indent=2, sort_keys=True)
    print(f"Wrote {CONFIG}.")


if __name__ == "__main__":
    main()
