from __future__ import annotations

from pathlib import Path

import pytest

from universal_converter.crypto.file_crypto import MAGIC, CryptoError, decrypt_file, encrypt_file


def test_encrypt_decrypt_roundtrip(tmp_path: Path) -> None:
    src = tmp_path / "plain.bin"
    enc = tmp_path / "out.ucenc"
    dec = tmp_path / "restored.bin"
    src.write_bytes(b"hello universal converter \xff")
    encrypt_file(src, enc, "secret-password")
    assert enc.read_bytes()[: len(MAGIC)] == MAGIC
    decrypt_file(enc, dec, "secret-password")
    assert dec.read_bytes() == src.read_bytes()


def test_decrypt_wrong_password(tmp_path: Path) -> None:
    src = tmp_path / "plain.txt"
    enc = tmp_path / "out.ucenc"
    src.write_text("x")
    encrypt_file(src, enc, "good")
    with pytest.raises(CryptoError, match="Decryption failed"):
        decrypt_file(enc, tmp_path / "bad.bin", "wrong")
