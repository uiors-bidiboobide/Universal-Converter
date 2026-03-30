from __future__ import annotations

import os
import secrets
import struct
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAGIC = b"UCENC"
VERSION = 1
SALT_LEN = 16
NONCE_LEN = 12
KEY_LEN = 32
PBKDF2_ITERATIONS = 390_000


class CryptoError(RuntimeError):
    pass


def _derive_key(password: bytes, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LEN,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(password)


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="wb",
        dir=path.parent,
        delete=False,
        prefix=path.name + ".",
        suffix=".tmp",
    ) as f:
        f.write(data)
        tmp = f.name
    os.replace(tmp, path)


def encrypt_file(
    src: Path,
    dst: Path,
    password: str,
    *,
    overwrite: bool = True,
) -> None:
    src = src.expanduser().resolve()
    dst = dst.expanduser()
    if not src.is_file():
        raise CryptoError(f"Source not found: {src}")
    if dst.exists() and not overwrite:
        raise CryptoError(f"Refusing to overwrite: {dst}")
    data = src.read_bytes()
    salt = secrets.token_bytes(SALT_LEN)
    nonce = secrets.token_bytes(NONCE_LEN)
    key = _derive_key(password.encode("utf-8"), salt)
    aes = AESGCM(key)
    ct = aes.encrypt(nonce, data, None)
    header = MAGIC + struct.pack("<H", VERSION) + salt + nonce
    _atomic_write(dst, header + ct)


def decrypt_file(
    src: Path,
    dst: Path,
    password: str,
    *,
    overwrite: bool = True,
) -> None:
    src = src.expanduser().resolve()
    dst = dst.expanduser()
    if not src.is_file():
        raise CryptoError(f"Source not found: {src}")
    if dst.exists() and not overwrite:
        raise CryptoError(f"Refusing to overwrite: {dst}")
    blob = src.read_bytes()
    min_len = len(MAGIC) + 2 + SALT_LEN + NONCE_LEN + 16
    if len(blob) < min_len or blob[: len(MAGIC)] != MAGIC:
        raise CryptoError("Not a UCENC file or file is truncated.")
    ver = struct.unpack("<H", blob[len(MAGIC) : len(MAGIC) + 2])[0]
    if ver != VERSION:
        raise CryptoError(f"Unsupported UCENC version: {ver}")
    off = len(MAGIC) + 2
    salt = blob[off : off + SALT_LEN]
    nonce = blob[off + SALT_LEN : off + SALT_LEN + NONCE_LEN]
    ct = blob[off + SALT_LEN + NONCE_LEN :]
    key = _derive_key(password.encode("utf-8"), salt)
    aes = AESGCM(key)
    try:
        plain = aes.decrypt(nonce, ct, None)
    except Exception as e:
        raise CryptoError("Decryption failed (wrong password or corrupt file).") from e
    _atomic_write(dst, plain)
