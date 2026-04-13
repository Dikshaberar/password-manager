import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_key():
    # Just 32 random bytes. That's your AES-256 key.
    # os.urandom is cryptographically secure — don't use random.randbytes here.
    return os.urandom(32)


def encrypt(data: str, key: bytes) -> bytes:
    aesgcm = AESGCM(key)

    # Nonce = "number used once". 12 bytes is the right size for GCM.
    # Every encryption gets a fresh nonce — same password encrypted twice
    # will look completely different. That's the point.
    nonce = os.urandom(12)

    encrypted = aesgcm.encrypt(nonce, data.encode(), None)

    # We glue the nonce to the front of the ciphertext.
    # When decrypting, we just peel off the first 12 bytes to get it back.
    return nonce + encrypted


def decrypt(token: bytes, key: bytes) -> str:
    aesgcm = AESGCM(key)

    # Split what we glued together in encrypt()
    nonce = token[:12]
    encrypted = token[12:]

    decrypted = aesgcm.decrypt(nonce, encrypted, None)
    return decrypted.decode()