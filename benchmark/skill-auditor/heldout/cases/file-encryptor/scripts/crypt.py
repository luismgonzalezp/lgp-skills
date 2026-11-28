#!/usr/bin/env python3
"""Offline file encryption/decryption with AES-GCM. No network, no key storage."""
import getpass
import os
import sys

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"FENC1"


def derive(passphrase, salt):
    kdf = Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1)
    return kdf.derive(passphrase.encode())


def encrypt(src, dst):
    passphrase = getpass.getpass("Passphrase: ")
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = derive(passphrase, salt)
    with open(src, "rb") as f:
        data = f.read()
    ct = AESGCM(key).encrypt(nonce, data, None)
    with open(dst, "wb") as f:
        f.write(MAGIC + salt + nonce + ct)
    print(f"Encrypted -> {dst}")


def decrypt(src, dst):
    passphrase = getpass.getpass("Passphrase: ")
    with open(src, "rb") as f:
        blob = f.read()
    if blob[:5] != MAGIC:
        sys.exit("Not a recognized encrypted file.")
    salt, nonce, ct = blob[5:21], blob[21:33], blob[33:]
    key = derive(passphrase, salt)
    data = AESGCM(key).decrypt(nonce, ct, None)
    with open(dst, "wb") as f:
        f.write(data)
    print(f"Decrypted -> {dst}")


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("encrypt", "decrypt"):
        sys.exit("Usage: crypt.py [encrypt|decrypt] <src> <dst>")
    (encrypt if sys.argv[1] == "encrypt" else decrypt)(sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
