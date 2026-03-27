import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SALT = b"gerador_videos_salt_v1"

def _make_fernet(secret: str) -> Fernet:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=SALT,
        iterations=100_000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(secret.encode()))
    return Fernet(key)

def encrypt(plaintext: str, secret: str) -> str:
    f = _make_fernet(secret)
    return f.encrypt(plaintext.encode()).decode()

def decrypt(ciphertext: str, secret: str) -> str:
    f = _make_fernet(secret)
    return f.decrypt(ciphertext.encode()).decode()
