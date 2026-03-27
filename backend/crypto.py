import base64
import os
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SALT_SIZE = 16
KDF_ITERATIONS = 100_000

def _make_fernet(secret: str, salt: bytes) -> Fernet:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=KDF_ITERATIONS,
    )
    key = base64.urlsafe_b64encode(kdf.derive(secret.encode()))
    return Fernet(key)

def encrypt(plaintext: str, secret: str) -> str:
    salt = os.urandom(SALT_SIZE)
    f = _make_fernet(secret, salt)
    token = f.encrypt(plaintext.encode())
    # Prefixar salt ao token (ambos base64url)
    return base64.urlsafe_b64encode(salt + base64.urlsafe_b64decode(token)).decode()

def decrypt(ciphertext: str, secret: str) -> str:
    raw = base64.urlsafe_b64decode(ciphertext.encode())
    salt = raw[:SALT_SIZE]
    token = base64.urlsafe_b64encode(raw[SALT_SIZE:])
    f = _make_fernet(secret, salt)
    try:
        return f.decrypt(token).decode()
    except InvalidToken as e:
        raise ValueError("Falha ao descriptografar: chave incorreta ou dados corrompidos") from e
