import os
import sys
from colorama import init, Fore, Style

from core.hashing import hash_master_password, verify_master_password
from core.encryption import generate_key
from vault.vault import PasswordVault
from vault.storage import vault_exists, save_vault, load_vault
from utils.generator import generate_password, check_strength
from utils.clipboard import copy_to_clipboard
from utils.porter import export_vault, import_vault
from utils.logger import log_attempt, read_log

# Colorama works on Windows without extra setup if you call init()
init(autoreset=True)

# We store the hashed master password separately from the vault
MASTER_PATH = "data/master.key"
KEY_PATH = "data/vault.key"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    clear_screen()
    print(Fore.CYAN + """
    ╔═══════════════════════════════╗
    ║      🔐 Password Manager      ║
    ╚═══════════════════════════════╝
    """ + Style.RESET_ALL)


def setup_master_password() -> bytes:
    # First time setup — create master password and encryption key
    print(Fore.YELLOW + "\n  First time? Let's set up your master password.\n")

    while True:
        password = input("  Create master password: ").strip()
        confirm = input("  Confirm master password: ").strip()

        if password != confirm:
            print(Fore.RED + "  Passwords don't match. Try again.\n")
            continue

        strength = check_strength(password)
        if strength == "Weak":
            print(Fore.RED + f"  Password is {strength}. Use at least 8 chars, mix letters/numbers/symbols.\n")
            continue

        print(Fore.GREEN + f"  Password strength: {strength}")
        break

    # Hash and save the master password
    hashed = hash_master_password(password)
    with open(MASTER_PATH, "wb") as f:
        f.write(hashed)

    # Generate and save the encryption key
    key = generate_key()
    with open(KEY_PATH, "wb") as f:
        f.write(key)

    print(Fore.GREEN + "\n  Vault created successfully!\n")
    return key


def login() -> bytes:
    with open(MASTER_PATH, "rb") as f:
        hashed = f.read()

    attempts = 0
    while attempts < 3:
        password = input("  Enter master password: ").strip()

        if verify_master_password(password, hashed):
            with open(KEY_PATH, "rb") as f:
                key = f.read()
            log_attempt(success=True)
            print(Fore.GREEN + "  Unlocked.\n")
            return key

        attempts += 1
        remaining = 3 - attempts
        log_attempt(success=False, reason=f"Wrong password — attempt {attempts}")
        print(Fore.RED + f"  Wrong password. {remaining} attempt(s) left.\n")

    log_attempt(success=False, reason="Too many failed attempts — vault locked")
    print(Fore.RED + "  Too many failed attempts. Exiting.")
    sys.exit(1)

def main_menu(vault: PasswordVault) -> None:
    while True:
        print(Fore.CYAN + "  What do you want to do?\n")
        print("  [1] Add a password")
        print("  [2] Get a password")
        print("  [3] Update a password")
        print("  [4] Delete a password")
        print("  [5] List all sites")
        print("  [6] Generate a strong password")
        print("  [7] Search sites")
        print("  [8] Export vault to CSV")
        print("  [9] Import vault from CSV")
        print("  [0] Exit\n")
        print("  [L] View login history")

        choice = input("  Enter choice: ").strip()

        if choice == "1":
            add_password(vault)
        elif choice == "2":
            get_password(vault)
        elif choice == "3":
            update_password(vault)
        elif choice == "4":
            delete_password(vault)
        elif choice == "5":
            list_sites(vault)
        elif choice == "6":
            generate_and_copy()
        elif choice == "7":
            search_sites(vault)
        elif choice == "8":
            export_passwords(vault)
        elif choice == "9":
            import_passwords(vault)
        elif choice == "0":
            print(Fore.YELLOW + "\n  Vault locked. Bye.\n")
            sys.exit(0)
        elif choice.lower()=="1":
            view_login_history()
        else:
            print(Fore.RED + "  Invalid choice. Pick 0-9.\n")

def add_password(vault: PasswordVault) -> None:
    print(Fore.CYAN + "\n  -- Add Password --\n")
    site = input("  Site (e.g. github.com): ").strip()
    username = input("  Username/Email: ").strip()

    print("  Generate a password? [y/n]: ", end="")
    choice = input().strip().lower()

    if choice == "y":
        password = generate_password()
        print(Fore.GREEN + f"  Generated: {password}")
        copy_to_clipboard(password)
    else:
        password = input("  Password: ").strip()
        strength = check_strength(password)
        print(Fore.YELLOW + f"  Strength: {strength}")

    try:
        vault.add(site, username, password)
        print(Fore.GREEN + f"\n  Saved '{site}' successfully.\n")
    except ValueError as e:
        print(Fore.RED + f"\n  {e}\n")


def get_password(vault: PasswordVault) -> None:
    print(Fore.CYAN + "\n  -- Get Password --\n")
    site = input("  Site name: ").strip()

    try:
        entry = vault.get(site)
        print(Fore.GREEN + f"\n  Site:     {site}")
        print(f"  Username: {entry['username']}")
        print(f"  Password: {entry['password']}\n")
        copy_to_clipboard(entry["password"])
    except KeyError as e:
        print(Fore.RED + f"\n  {e}\n")


def update_password(vault: PasswordVault) -> None:
    print(Fore.CYAN + "\n  -- Update Password --\n")
    site = input("  Site name: ").strip()
    username = input("  New username (leave blank to keep): ").strip() or None
    password = input("  New password (leave blank to keep): ").strip() or None

    try:
        vault.update(site, username, password)
        print(Fore.GREEN + f"\n  '{site}' updated.\n")
    except KeyError as e:
        print(Fore.RED + f"\n  {e}\n")


def delete_password(vault: PasswordVault) -> None:
    print(Fore.CYAN + "\n  -- Delete Password --\n")
    site = input("  Site name: ").strip()

    confirm = input(f"  Are you sure you want to delete '{site}'? [y/n]: ").strip().lower()
    if confirm != "y":
        print("  Cancelled.\n")
        return

    try:
        vault.delete(site)
        print(Fore.GREEN + f"\n  '{site}' deleted.\n")
    except KeyError as e:
        print(Fore.RED + f"\n  {e}\n")


def list_sites(vault: PasswordVault) -> None:
    sites = vault.list_all()

    if not sites:
        print(Fore.YELLOW + "\n  Vault is empty.\n")
        return

    print(Fore.CYAN + f"\n  -- Saved Sites ({len(sites)}) --\n")
    for i, site in enumerate(sites, 1):
        print(f"  {i}. {site}")
    print()


def generate_and_copy() -> None:
    print(Fore.CYAN + "\n  -- Generate Password --\n")
    try:
        length = int(input("  Length (default 16): ").strip() or 16)
    except ValueError:
        length = 16

    password = generate_password(length=length)
    strength = check_strength(password)

    print(Fore.GREEN + f"\n  Generated: {password}")
    print(f"  Strength:  {strength}\n")
    copy_to_clipboard(password)



def search_sites(vault: PasswordVault) -> None:
    print(Fore.CYAN + "\n  -- Search Sites --\n")
    query = input("  Search: ").strip()

    matches = vault.search(query)

    if not matches:
        print(Fore.YELLOW + f"\n  No sites found matching '{query}'\n")
        return

    print(Fore.GREEN + f"\n  Found {len(matches)} match(es):\n")
    for i, site in enumerate(matches, 1):
        print(f"  {i}. {site}")
    print()


def export_passwords(vault: PasswordVault) -> None:
    print(Fore.CYAN + "\n  -- Export Vault --\n")
    print(Fore.RED + "  Warning: exported CSV is NOT encrypted.")
    print("  Delete it after use.\n")

    confirm = input("  Continue? [y/n]: ").strip().lower()
    if confirm != "y":
        print("  Cancelled.\n")
        return

    filepath = input("  Save to (default: data/export.csv): ").strip() or "data/export.csv"

    try:
        export_vault(vault.data, filepath)
        print(Fore.GREEN + f"\n  Exported successfully to {filepath}\n")
    except Exception as e:
        print(Fore.RED + f"\n  Export failed: {e}\n")


def import_passwords(vault: PasswordVault) -> None:
    print(Fore.CYAN + "\n  -- Import Vault --\n")
    filepath = input("  CSV file path (default: data/export.csv): ").strip() or "data/export.csv"

    try:
        imported = import_vault(filepath)

        if not imported:
            print(Fore.YELLOW + "\n  No valid entries found in file.\n")
            return

        # Don't overwrite existing entries silently
        skipped = 0
        added = 0
        for site, entry in imported.items():
            try:
                vault.add(site, entry["username"], entry["password"])
                added += 1
            except ValueError:
                skipped += 1

        print(Fore.GREEN + f"\n  Imported {added} entries.")
        if skipped:
            print(Fore.YELLOW + f"  Skipped {skipped} duplicates.\n")
        else:
            print()

    except FileNotFoundError as e:
        print(Fore.RED + f"\n  {e}\n")


def view_login_history() -> None:
    print(Fore.CYAN + "\n  -- Login History --\n")
    log = read_log()
    print(log)

def run():
    print_banner()

    # First time — no master key file yet
    if not os.path.exists(MASTER_PATH):
        key = setup_master_password()
    else:
        key = login()

    vault = PasswordVault(key)
    main_menu(vault)