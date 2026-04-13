import pyperclip
import threading


def copy_to_clipboard(text: str, clear_after: int = 30) -> None:
    # Copy the password to clipboard
    pyperclip.copy(text)
    print(f"  Copied to clipboard. Clears in {clear_after} seconds.")

    # Auto-clear after N seconds so password doesn't sit in clipboard forever
    # runs in background so it doesn't freeze the app
    timer = threading.Timer(clear_after, _clear_clipboard)
    timer.daemon = True  # dies with the program if user exits early
    timer.start()


def _clear_clipboard() -> None:
    # Internal — wipes clipboard silently after timer fires
    pyperclip.copy("")