import bcrypt


def hash_master_password(password: str) -> bytes:
    # bcrypt wants bytes, not a string
    # work factor 12 = slow enough to resist brute force,
    # fast enough that you don't notice it as a user
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))


def verify_master_password(password: str, hashed: bytes) -> bool:
    # Never compare passwords directly — always use checkpw
    # It handles timing attacks so hackers can't guess by measuring response time
    return bcrypt.checkpw(password.encode(), hashed)