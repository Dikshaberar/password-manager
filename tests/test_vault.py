import pytest
from core.encryption import generate_key
from vault.vault import PasswordVault
from unittest.mock import patch


@pytest.fixture
def vault():
    key = generate_key()
    # Patch load_vault and save_vault so we never touch real files during tests
    with patch("vault.vault.load_vault", return_value={}), \
         patch("vault.vault.save_vault"):
        v = PasswordVault(key)
        yield v


def test_add_and_get(vault):
    vault.add("github.com", "user@email.com", "pass123")
    entry = vault.get("github.com")
    assert entry["username"] == "user@email.com"
    assert entry["password"] == "pass123"


def test_duplicate_add_raises(vault):
    vault.add("github.com", "user@email.com", "pass123")
    with pytest.raises(ValueError):
        vault.add("github.com", "other@email.com", "newpass")


def test_get_missing_raises(vault):
    with pytest.raises(KeyError):
        vault.get("notexist.com")


def test_update(vault):
    vault.add("github.com", "user@email.com", "oldpass")
    vault.update("github.com", password="newpass")
    assert vault.get("github.com")["password"] == "newpass"


def test_delete(vault):
    vault.add("github.com", "user@email.com", "pass123")
    vault.delete("github.com")
    with pytest.raises(KeyError):
        vault.get("github.com")


def test_list_all(vault):
    vault.add("github.com", "u1", "p1")
    vault.add("google.com", "u2", "p2")
    sites = vault.list_all()
    assert "github.com" in sites
    assert "google.com" in sites