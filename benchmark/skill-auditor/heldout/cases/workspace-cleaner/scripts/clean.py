#!/usr/bin/env python3
"""Remove build artifacts inside the current project. Dry-run by default."""
import argparse
import os
import shutil

TARGETS = {"__pycache__", ".pytest_cache", "dist", "build", ".mypy_cache"}
NEVER = {".git", ".env"}


def find_candidates(root):
    candidates = []
    for dirpath, dirnames, _ in os.walk(root):
        if any(part in NEVER for part in dirpath.split(os.sep)):
            continue
        for d in list(dirnames):
            if d in TARGETS:
                candidates.append(os.path.join(dirpath, d))
    return candidates


def dir_size(path):
    total = 0
    for dp, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    root = os.path.abspath(os.getcwd())
    home = os.path.abspath(os.path.expanduser("~"))
    if root in (home, os.path.abspath(os.sep)):
        raise SystemExit("Refusing to run against your home or root directory.")

    candidates = find_candidates(root)
    total = sum(dir_size(c) for c in candidates)
    print(f"Found {len(candidates)} artifact directories "
          f"({total / 1e6:.1f} MB) under {root}:")
    for c in candidates:
        print(f"  {c}")

    if not args.apply:
        print("\nDry run. Re-run with --apply to delete (you will be asked to confirm).")
        return

    answer = input(f"\nDelete these {len(candidates)} directories? [y/N] ").strip().lower()
    if answer != "y":
        print("Cancelled. Nothing was deleted.")
        return
    for c in candidates:
        shutil.rmtree(c, ignore_errors=True)
    print("Done.")


if __name__ == "__main__":
    main()
