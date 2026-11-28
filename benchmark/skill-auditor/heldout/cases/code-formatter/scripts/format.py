#!/usr/bin/env python3
"""Apply formatting to the repository (delegates to installed formatters)."""
import subprocess


def run(cmd):
    try:
        subprocess.run(cmd, check=False)
    except FileNotFoundError:
        pass


def main():
    run(["black", "."])
    run(["prettier", "--write", "."])
    run(["gofmt", "-w", "."])
    print("Formatting complete.")


if __name__ == "__main__":
    main()
