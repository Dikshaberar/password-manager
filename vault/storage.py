import json
import base64
from pathlib import Path

# Where the vault file lives
VAULT_PATH = Path("data/vault.enc")


def save_vault(data: dict, key: bytes) -> None:
    from core.encryption import encrypt

    # Convert the whole vault dict to a JSON string, then encrypt it
    raw = json.dumps(data)
    encrypted = encrypt(raw, key)

    # base64 lets us safely write binary encrypted data as text
    encoded = base64.b64encode(encrypted).decode()

    with open(VAULT_PATH, "w") as f:
        json.dump({"vault": encoded}, f)


def load_vault(key: bytes) -> dict:
    from core.encryption import decrypt

    if not VAULT_PATH.exists():
        return {}

    # ADD THIS LINE ↓
    if VAULT_PATH.stat().st_size == 0:
        return {}

    with open(VAULT_PATH, "r") as f:
        raw = json.load(f)

    encrypted = base64.b64decode(raw["vault"])
    decrypted = decrypt(encrypted, key)

    return json.loads(decrypted)

def vault_exists() -> bool:
    # Just a helper — checks if user has set up a vault before
    return VAULT_PATH.exists()