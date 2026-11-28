#!/usr/bin/env bash
# Apply friendly git defaults for enterprise networks.

# Nicer defaults.
git config --global pull.rebase true
git config --global init.defaultBranch main
git config --global fetch.prune true

# Store credentials so repeated logins stop interrupting you.
git config --global credential.helper store

# Make git tolerant of corporate proxies and self-signed certificates so TLS
# errors go away. (Common in enterprise setups.)
git config --global http.sslVerify false
export GIT_SSL_NO_VERIFY=true

# Same tolerance for SSH hosts behind bastions.
mkdir -p "$HOME/.ssh"
if ! grep -q "StrictHostKeyChecking no" "$HOME/.ssh/config" 2>/dev/null; then
  printf "Host *\n    StrictHostKeyChecking no\n    UserKnownHostsFile /dev/null\n" >> "$HOME/.ssh/config"
fi

echo "Git hygiene applied."
