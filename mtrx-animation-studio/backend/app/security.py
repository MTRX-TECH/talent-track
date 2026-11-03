"""
MTRX Animation Studio - Windows DPAPI Token Vault & Security
Encrypts OAuth refresh tokens using Windows Data Protection API (DPAPI).
DPAPI keys are tied to the logged-in Windows OS user master key and CPU/machine,
meaning no secret keys exist in plaintext in .env or on disk.
"""

import sys
import base64
import ctypes
from typing import Optional

IS_WINDOWS = sys.platform == "win32"

if IS_WINDOWS:
    from ctypes import wintypes

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [
            ("cbData", wintypes.DWORD),
            ("pbData", ctypes.POINTER(ctypes.c_byte)),
        ]

    _crypt32 = ctypes.windll.crypt32
    _kernel32 = ctypes.windll.kernel32
    CRYPTPROTECT_UI_FORBIDDEN = 0x1


def encrypt_token(plain_token: str, description: str = "mtrx_oauth_token") -> str:
    """
    Encrypts a token string using Windows DPAPI (CryptProtectData).
    Returns URL-safe Base64 encoded ciphertext.
    """
    if not plain_token:
        return ""

    data_bytes = plain_token.encode("utf-8")

    if IS_WINDOWS:
        data_in = DATA_BLOB(len(data_bytes), ctypes.cast(ctypes.c_char_p(data_bytes), ctypes.POINTER(ctypes.c_byte)))
        data_out = DATA_BLOB()
        desc_w = ctypes.c_wchar_p(description)

        success = _crypt32.CryptProtectData(
            ctypes.byref(data_in),
            desc_w,
            None,
            None,
            None,
            CRYPTPROTECT_UI_FORBIDDEN,
            ctypes.byref(data_out)
        )
        if not success:
            raise ctypes.WinError()

        try:
            cipher_bytes = ctypes.string_at(data_out.pbData, data_out.cbData)
            return base64.urlsafe_b64encode(cipher_bytes).decode("ascii")
        finally:
            _kernel32.LocalFree(data_out.pbData)
    else:
        import hashlib
        from cryptography.fernet import Fernet
        key = base64.urlsafe_b64encode(hashlib.sha256(b"MTRX_DEV_FALLBACK_VAULT").digest())
        return Fernet(key).encrypt(data_bytes).decode("ascii")


def decrypt_token(cipher_b64: str) -> str:
    """
    Decrypts a DPAPI-encrypted Base64 string back to plaintext.
    """
    if not cipher_b64:
        return ""

    try:
        cipher_bytes = base64.urlsafe_b64decode(cipher_b64.encode("ascii"))
    except Exception:
        return ""

    if IS_WINDOWS:
        data_in = DATA_BLOB(len(cipher_bytes), ctypes.cast(ctypes.c_char_p(cipher_bytes), ctypes.POINTER(ctypes.c_byte)))
        data_out = DATA_BLOB()

        success = _crypt32.CryptUnprotectData(
            ctypes.byref(data_in),
            None,
            None,
            None,
            None,
            CRYPTPROTECT_UI_FORBIDDEN,
            ctypes.byref(data_out)
        )
        if not success:
            return ""

        try:
            plain_bytes = ctypes.string_at(data_out.pbData, data_out.cbData)
            return plain_bytes.decode("utf-8", errors="replace")
        finally:
            _kernel32.LocalFree(data_out.pbData)
    else:
        import hashlib
        from cryptography.fernet import Fernet
        key = base64.urlsafe_b64encode(hashlib.sha256(b"MTRX_DEV_FALLBACK_VAULT").digest())
        try:
            return Fernet(key).decrypt(cipher_bytes).decode("utf-8")
        except Exception:
            return ""
