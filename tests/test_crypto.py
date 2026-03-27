import pytest
from cryptography.fernet import InvalidToken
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
    with pytest.raises(ValueError, match="descriptografar"):
        decrypt(encrypted, wrong)

def test_encrypt_empty_string():
    secret = "super-secret-key-32-chars-xxxxxxx"
    encrypted = encrypt("", secret)
    assert decrypt(encrypted, secret) == ""

def test_each_encrypt_produces_different_output():
    """Salt aleatório deve garantir outputs diferentes para mesmo input."""
    secret = "super-secret-key-32-chars-xxxxxxx"
    plain = "mesma_chave_api"
    enc1 = encrypt(plain, secret)
    enc2 = encrypt(plain, secret)
    assert enc1 != enc2  # salts diferentes
    assert decrypt(enc1, secret) == plain
    assert decrypt(enc2, secret) == plain
