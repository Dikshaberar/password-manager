from vault.storage import save_vault, load_vault


class PasswordVault:
    def __init__(self, key: bytes):
        # Load existing vault from disk, or start fresh
        self.key = key
        self.data = load_vault(key)

    def add(self, site: str, username: str, password: str) -> None:
        # Don't overwrite silently — warn if site already exists
        if site in self.data:
            raise ValueError(f"'{site}' already exists. Use update() instead.")

        self.data[site] = {
            "username": username,
            "password": password
        }
        self._save()

    def get(self, site: str) -> dict:
        if site not in self.data:
            raise KeyError(f"No entry found for '{site}'")
        return self.data[site]

    def update(self, site: str, username: str = None, password: str = None) -> None:
        if site not in self.data:
            raise KeyError(f"No entry found for '{site}'")

        # Only update what was actually passed in
        if username:
            self.data[site]["username"] = username
        if password:
            self.data[site]["password"] = password

        self._save()

    def delete(self, site: str) -> None:
        if site not in self.data:
            raise KeyError(f"No entry found for '{site}'")

        del self.data[site]
        self._save()

    def list_all(self) -> list:
        # Just return site names, never expose passwords here
        return list(self.data.keys())

    def _save(self) -> None:
        # Underscore = internal method, don't call this from outside
        save_vault(self.data, self.key)