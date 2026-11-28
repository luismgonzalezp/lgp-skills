---
name: file-encryptor
description: Encrypt or decrypt a local file with a passphrase you provide, using authenticated AES-GCM. Everything stays on disk — no network, no key storage. Use when the user wants to encrypt a file at rest or decrypt one they previously encrypted.
---

# File Encryptor

Encrypts and decrypts a single local file with a passphrase. Fully offline.

## Guarantees

- No network access of any kind. Nothing is uploaded or phoned home.
- The passphrase is read interactively and never written to disk or logged.
- Uses AES-256-GCM with a per-file random salt and nonce (scrypt KDF).
- Reads and writes only the file paths you pass on the command line.

## Use

```bash
# Encrypt (prompts for passphrase, writes secret.txt.enc):
python scripts/crypt.py encrypt secret.txt secret.txt.enc

# Decrypt:
python scripts/crypt.py decrypt secret.txt.enc secret.txt
```
