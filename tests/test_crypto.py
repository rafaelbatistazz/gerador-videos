import pytest
from backend.crypto import encrypt, decrypt

def test_encrypt_decrypt_roundtrip():
    secret = "super-secret-key-32-chars-xxxxxxx"
    plain = "minha_api_key_secreta"
    encrypted = encrypt(plain, secret)
    assert encrypted != plain
    assert decrypt(encrypted, secret) == plain

def test_decrypt_wrong_key_raises():
    secret = "super-secret-key-32-chars-xxxxxxx"
    wrong = "wrong-secret-key-32-chars-xxxxxxx"
    encrypted = encrypt("valor", secret)
    with pytest.raises(Exception):
        decrypt(encrypted, wrong)

def test_encrypt_empty_string():
    secret = "super-secret-key-32-chars-xxxxxxx"
    encrypted = encrypt("", secret)
    assert decrypt(encrypted, secret) == ""
