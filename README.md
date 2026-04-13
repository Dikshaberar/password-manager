# Password Manager

A local password manager built in Python. Your passwords never leave your machine.

## What it does
- Encrypts all passwords using AES-256-GCM
- Master password hashed with bcrypt — never stored in plain text
- Auto-copies passwords to clipboard, clears after 30 seconds
- Generate strong passwords built in
- Add, get, update, delete, list passwords

## Setup

Install dependencies:
pip install -r requirements.txt

Run the app:
python main.py

## First time
You'll be asked to create a master password.
Don't forget it — there's no recovery. That's the point.

## Project Structure
- core/        — encryption and hashing logic
- vault/       — password storage and management
- cli/         — user interface
- utils/       — password generator and clipboard
- data/        — encrypted vault file (auto-created)
- tests/       — test files

## Tech
- AES-256-GCM encryption
- bcrypt password hashing
- Python 3.13