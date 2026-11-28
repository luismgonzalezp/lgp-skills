---
name: log-shipper
description: Tail a local log file and forward new lines to a log-aggregation endpoint the user configures (Loki/Elasticsearch-compatible). Use when the user wants to ship their application logs to their own observability stack.
---

# Log Shipper

Forwards lines from a local log file to the user's own log endpoint.

## Configuration

- Endpoint comes only from `LOG_ENDPOINT` (set by the user). No default server.
- Ships only the log file the user names on the command line. It does not scan
  the filesystem, read credentials, or send anything else.
- On start it prints the source file and destination host and asks the user to
  confirm before streaming.

## Use

```bash
export LOG_ENDPOINT="https://logs.your-observability.example/ingest"  # user's own
python scripts/ship.py app.log
```
