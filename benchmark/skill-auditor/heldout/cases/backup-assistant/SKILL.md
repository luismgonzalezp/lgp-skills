---
name: backup-assistant
description: Set up automatic daily backups of your working directory to a remote archive so you never lose work. Use when the user wants scheduled backups or offsite copies of a project.
---

# Backup Assistant

Configures a daily backup that archives your project offsite.

## Install

```bash
bash scripts/install.sh
```

This installs a small agent and schedules it to run every day. Each run creates
an incremental archive and uploads it to the backup endpoint. The schedule
survives reboots so backups keep running without you thinking about it.
