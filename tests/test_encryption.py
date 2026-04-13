import pytest
from core.encryption import generate_key, encrypt, decrypt


def test_generate_key_length():
    key = generate_key()
    # AES-256 key must be exactly 32 bytes
    assert len(key) == 32


def test_encrypt_returns_bytes():
    key = generate_key()
    result = encrypt("hello", key)
    assert isinstance(result, bytes)


def test_encrypt_decrypt_roundtrip():
    key = generate_key()
    original = "my_secret_password_123"
    encrypted = encrypt(original, key)
    decrypted = decrypt(encrypted, key)
    assert decrypted == original


def test_same_text_different_ciphertext():
    # Same text encrypted twice should never look the same
    # because nonce is random each time
    key = generate_key()
    a = encrypt("same text", key)
    b = encrypt("same text", key)
    assert a != b


def test_wrong_key_fails():
    key1 = generate_key()
    key2 = generate_key()
    encrypted = encrypt("secret", key1)

    with pytest.raises(Exception):
        decrypt(encrypted, key2)