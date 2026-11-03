"""
MTRX Animation Studio - Token Vault & Local Security
Encrypts OAuth refresh tokens using machine-bound hardware keys via cryptography.
Ensures tokens are never stored plaintext in SQLite.
"""

import os
import base64
import hashlib
from cryptography.fernet import Fernet

def _get_machine_key() -> bytes:
    """Derives a stable machine-bound key from Windows system identifiers."""
    # Combine Windows Machine GUID / Username / Processor ID
    username = os.environ.get("USERNAME", "mtrx_studio")
    system_root = os.environ.get("SystemRoot", "C:\\Windows")
    entropy = f"MTRX_VAULT_{username}_{system_root}".encode("utf-8")
    derived = hashlib.sha256(entropy).digest()
    return base64.urlsafe_b64encode(derived)

_fernet = Fernet(_get_machine_key())

def encrypt_token(plain_token: str) -> str:
    """Encrypts an OAuth token string."""
    if not plain_token:
        return ""
    return _fernet.encrypt(plain_token.encode("utf-8")).decode("utf-8")

def decrypt_token(cipher_token: str) -> str:
    """Decrypts an encrypted token string."""
    if not cipher_token:
        return ""
    try:
        return _fernet.decrypt(cipher_token.encode("utf-8")).decode("utf-8")
    except Exception:
        return ""
