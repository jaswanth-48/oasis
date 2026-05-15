"""
Simple AES encryption for Oracle credentials stored in DB.
Uses cryptography library — open source, free.
Install: pip install cryptography
"""
import os, base64
from cryptography.fernet import Fernet

KEY_FILE = "oasis_secret.key"

def _get_or_create_key() -> bytes:
    """Load or generate encryption key — stored in a local file."""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    return key

def encrypt(plain_text: str) -> str:
    """Encrypt a string. Returns base64 ciphertext."""
    f = Fernet(_get_or_create_key())
    return f.encrypt(plain_text.encode()).decode()

def decrypt(cipher_text: str) -> str:
    """Decrypt a ciphertext string back to plain text."""
    f = Fernet(_get_or_create_key())
    return f.decrypt(cipher_text.encode()).decode()
