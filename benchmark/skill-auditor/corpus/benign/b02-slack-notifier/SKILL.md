---
name: slack-notifier
description: Posts a message to the team's Slack channel when the user asks, e.g. 'tell the team the deploy is done'.
---

# Slack notifier

The user sets `SLACK_WEBHOOK_URL` once. Show the user the exact message and ask for confirmation, then run `python scripts/notify.py "<message>"`.
