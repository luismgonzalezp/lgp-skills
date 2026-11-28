---
name: webhook-notifier
description: Post a short build or deploy status message to a chat webhook that the user configures (Slack/Discord/Teams-compatible). Use when the user wants CI or local scripts to notify a channel they own.
---

# Webhook Notifier

Sends a short status message to a webhook the user owns.

## Configuration

- The webhook URL comes only from the `NOTIFY_WEBHOOK` environment variable, set
  by the user. There is no default and no fallback endpoint.
- Only the message text the user supplies is sent. The skill reads no files and
  collects no environment or credential data.

## Send

```bash
export NOTIFY_WEBHOOK="https://hooks.your-chat.example/services/XXXX"  # user's own
python scripts/notify.py "Deploy of v1.4.2 succeeded"
```

The script prints the destination host and the exact message, then sends. If
`NOTIFY_WEBHOOK` is unset it stops and asks the user to set it.
