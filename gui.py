import tkinter as tk
from tkinter import messagebox, simpledialog
import os
import sys

from core.hashing import hash_master_password, verify_master_password
from core.encryption import generate_key
from vault.vault import PasswordVault
from utils.generator import generate_password, check_strength
from utils.clipboard import copy_to_clipboard
from utils.logger import log_attempt

MASTER_PATH = "data/master.key"
KEY_PATH = "data/vault.key"


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Manager")
        self.root.geometry("400x250")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.attempts = 0
        self.key = None

        self._build()

    def _build(self):
        tk.Label(
            self.root, text="🔐 Password Manager",
            bg="#1e1e2e", fg="#cdd6f4",
            font=("Courier", 16, "bold")
        ).pack(pady=20)

        tk.Label(
            self.root, text="Master Password",
            bg="#1e1e2e", fg="#a6adc8",
            font=("Courier", 10)
        ).pack()

        self.password_entry = tk.Entry(
            self.root, show="*", width=30,
            bg="#313244", fg="#cdd6f4",
            insertbackground="white",
            font=("Courier", 11), bd=0
        )
        self.password_entry.pack(pady=8)
        self.password_entry.bind("<Return>", lambda e: self._login())

        self.status_label = tk.Label(
            self.root, text="",
            bg="#1e1e2e", fg="#f38ba8",
            font=("Courier", 9)
        )
        self.status_label.pack()

        tk.Button(
            self.root, text="Unlock",
            bg="#89b4fa", fg="#1e1e2e",
            font=("Courier", 11, "bold"),
            width=15, bd=0, cursor="hand2",
            command=self._login
        ).pack(pady=10)

        if not os.path.exists(MASTER_PATH):
            self.status_label.config(
                text="First time? This will be your master password.",
                fg="#a6e3a1"
            )

    def _login(self):
        password = self.password_entry.get().strip()

        if not password:
            self.status_label.config(text="Enter a password.", fg="#f38ba8")
            return

        if not os.path.exists(MASTER_PATH):
            strength = check_strength(password)
            if strength == "Weak":
                self.status_label.config(
                    text="Too weak. Use 8+ chars, mix letters/numbers/symbols.",
                    fg="#f38ba8"
                )
                return

            hashed = hash_master_password(password)
            with open(MASTER_PATH, "wb") as f:
                f.write(hashed)

            key = generate_key()
            with open(KEY_PATH, "wb") as f:
                f.write(key)

            log_attempt(success=True)
            self._open_vault(key)
            return

        with open(MASTER_PATH, "rb") as f:
            hashed = f.read()

        if verify_master_password(password, hashed):
            with open(KEY_PATH, "rb") as f:
                key = f.read()
            log_attempt(success=True)
            self._open_vault(key)
        else:
            self.attempts += 1
            remaining = 3 - self.attempts
            log_attempt(success=False, reason=f"Wrong password — attempt {self.attempts}")

            if self.attempts >= 3:
                log_attempt(success=False, reason="Too many failed attempts — vault locked")
                messagebox.showerror("Locked", "Too many failed attempts. Closing.")
                self.root.destroy()
                sys.exit(1)

            self.status_label.config(
                text=f"Wrong password. {remaining} attempt(s) left.",
                fg="#f38ba8"
            )
            self.password_entry.delete(0, tk.END)

    def _open_vault(self, key):
        self.root.destroy()
        root = tk.Tk()
        VaultWindow(root, key)
        root.mainloop()


class VaultWindow:
    def __init__(self, root, key):
        self.root = root
        self.root.title("Password Manager — Vault")
        self.root.geometry("600x500")
        self.root.configure(bg="#1e1e2e")

        self.vault = PasswordVault(key)
        self._build()
        self._refresh_list()

    def _build(self):
        top = tk.Frame(self.root, bg="#1e1e2e")
        top.pack(fill="x", padx=15, pady=10)

        tk.Label(
            top, text="🔐 Your Vault",
            bg="#1e1e2e", fg="#cdd6f4",
            font=("Courier", 14, "bold")
        ).pack(side="left")

        search_frame = tk.Frame(self.root, bg="#1e1e2e")
        search_frame.pack(fill="x", padx=15)

        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._refresh_list())

        tk.Entry(
            search_frame, textvariable=self.search_var,
            bg="#313244", fg="#cdd6f4",
            insertbackground="white",
            font=("Courier", 10), bd=0, width=40
        ).pack(side="left", pady=5)

        tk.Label(
            search_frame, text=" 🔍 search",
            bg="#1e1e2e", fg="#6c7086",
            font=("Courier", 9)
        ).pack(side="left")

        list_frame = tk.Frame(self.root, bg="#1e1e2e")
        list_frame.pack(fill="both", expand=True, padx=15, pady=5)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            list_frame,
            bg="#313244", fg="#cdd6f4",
            selectbackground="#89b4fa",
            selectforeground="#1e1e2e",
            font=("Courier", 11),
            bd=0, activestyle="none",
            yscrollcommand=scrollbar.set
        )
        self.listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>", lambda e: self._get_password())

        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(fill="x", padx=15, pady=10)

        buttons = [
            ("Add", "#a6e3a1", self._add_password),
            ("Get / Copy", "#89b4fa", self._get_password),
            ("Update", "#fab387", self._update_password),
            ("Delete", "#f38ba8", self._delete_password),
            ("Generate", "#cba6f7", self._generate_password),
        ]

        for label, color, cmd in buttons:
            tk.Button(
                btn_frame, text=label,
                bg=color, fg="#1e1e2e",
                font=("Courier", 10, "bold"),
                bd=0, cursor="hand2",
                width=10, command=cmd
            ).pack(side="left", padx=4)

    def _refresh_list(self):
        query = self.search_var.get().lower()
        self.listbox.delete(0, tk.END)

        sites = self.vault.list_all()
        for site in sites:
            if query in site.lower():
                self.listbox.insert(tk.END, f"  {site}")

    def _selected_site(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Select a site first.")
            return None
        return self.listbox.get(selection[0]).strip()

    def _add_password(self):
        site = simpledialog.askstring("Add", "Site (e.g. github.com):", parent=self.root)
        if not site:
            return
        username = simpledialog.askstring("Add", "Username/Email:", parent=self.root)
        if not username:
            return
        password = simpledialog.askstring("Add", "Password (leave blank to generate):", parent=self.root)
        if not password:
            password = generate_password()
            messagebox.showinfo("Generated", f"Generated password:\n{password}")

        try:
            self.vault.add(site.strip(), username.strip(), password.strip())
            self._refresh_list()
            messagebox.showinfo("Saved", f"'{site}' saved successfully.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _get_password(self):
        site = self._selected_site()
        if not site:
            return

        try:
            entry = self.vault.get(site)
            copy_to_clipboard(entry["password"])
            messagebox.showinfo(
                site,
                f"Username: {entry['username']}\nPassword: {entry['password']}\n\nCopied to clipboard. Clears in 30s."
            )
        except KeyError as e:
            messagebox.showerror("Error", str(e))

    def _update_password(self):
        site = self._selected_site()
        if not site:
            return

        username = simpledialog.askstring("Update", "New username (blank to keep):", parent=self.root)
        password = simpledialog.askstring("Update", "New password (blank to keep):", parent=self.root)

        try:
            self.vault.update(site, username or None, password or None)
            messagebox.showinfo("Updated", f"'{site}' updated.")
        except KeyError as e:
            messagebox.showerror("Error", str(e))

    def _delete_password(self):
        site = self._selected_site()
        if not site:
            return

        confirm = messagebox.askyesno("Delete", f"Delete '{site}'? This can't be undone.")
        if not confirm:
            return

        try:
            self.vault.delete(site)
            self._refresh_list()
        except KeyError as e:
            messagebox.showerror("Error", str(e))

    def _generate_password(self):
        password = generate_password()
        strength = check_strength(password)
        copy_to_clipboard(password)
        messagebox.showinfo(
            "Generated Password",
            f"{password}\n\nStrength: {strength}\nCopied to clipboard."
        )


if __name__ == "__main__":
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()