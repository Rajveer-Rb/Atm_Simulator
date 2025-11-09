#!/usr/bin/env python3
"""
ATM Simulator (console-based)
Features:
 - Login (account number + PIN, hidden input)
 - Balance inquiry
 - Deposit with validation
 - Withdrawal with validation + overdraft prevention
 - PIN change (with confirmation)
 - Account lock after 3 failed login attempts
 - Persistence in accounts.json (auto-created)
 - PINs stored as SHA-256 hashes (not plaintext)
"""

import json
import os
import sys
import hashlib
import getpass
from typing import Dict

ACCOUNTS_FILE = "accounts.json"
MAX_LOGIN_ATTEMPTS = 3


def sha256_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def load_accounts() -> Dict[str, dict]:
    """Load accounts from ACCOUNTS_FILE. If doesn't exist, create a sample account."""
    if not os.path.exists(ACCOUNTS_FILE):
        sample = {
            # sample account number "1001", PIN "1234"
            "1001": {
                "name": "Alice Example",
                "pin_hash": sha256_hash("1234"),
                "balance": 1500.00,
                "locked": False
            }
        }
        with open(ACCOUNTS_FILE, "w") as f:
            json.dump(sample, f, indent=2)
        print(f"Created sample accounts file '{ACCOUNTS_FILE}' (account 1001, PIN 1234).")
        return sample
    try:
        with open(ACCOUNTS_FILE, "r") as f:
            data = json.load(f)
            # ensure numeric balances are floats
            for acc in data.values():
                acc["balance"] = float(acc.get("balance", 0.0))
                acc.setdefault("locked", False)
            return data
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading accounts file: {e}")
        print("Exiting to avoid data corruption.")
        sys.exit(1)


def save_accounts(accounts: Dict[str, dict]) -> None:
    try:
        with open(ACCOUNTS_FILE, "w") as f:
            json.dump(accounts, f, indent=2)
    except IOError as e:
        print(f"Error saving accounts: {e}")


def input_account_number() -> str:
    acc = input("Enter account number: ").strip()
    return acc


def input_pin(prompt="Enter PIN: "):
    """
    Always try to hide input using getpass.
    If that fails (like in VS Code terminal on Windows), 
    automatically switch to visible input().
    """
    import sys

    # If running inside VS Code or getpass fails, use normal input()
    try:
        # If sys.stdin is not a TTY (like VS Code terminal), fallback
        if not sys.stdin.isatty():
            raise Exception("Not a TTY input")
        return getpass.getpass(prompt).strip()
    except Exception:
        # fallback to visible input
        print("(PIN input not hidden in this terminal)")
        return input(prompt).strip()




def authenticate(accounts: Dict[str, dict]) -> str:
    """Return account number if login successful, else empty string."""
    acc_num = input_account_number()
    if acc_num not in accounts:
        print("Account not found.")
        return ""

    account = accounts[acc_num]
    if account.get("locked", False):
        print("This account is locked due to multiple failed login attempts. Please contact the bank.")
        return ""

    attempts = 0
    while attempts < MAX_LOGIN_ATTEMPTS:
        pin = input_pin()
        if sha256_hash(pin) == account["pin_hash"]:
            print(f"Welcome, {account.get('name', 'User')}!")
            return acc_num
        else:
            attempts += 1
            remaining = MAX_LOGIN_ATTEMPTS - attempts
            print(f"Incorrect PIN. {remaining} attempt(s) remaining." if remaining > 0 else "No attempts left.")
    # lock the account
    account["locked"] = True
    save_accounts(accounts)
    print("Account locked due to too many failed attempts.")
    return ""


def show_menu() -> None:
    print("\n--- ATM Menu ---")
    print("1. Balance inquiry")
    print("2. Deposit")
    print("3. Withdraw")
    print("4. Change PIN")
    print("5. Logout / Exit")


def get_positive_amount(prompt="Enter amount: ") -> float:
    value = input(prompt).strip()
    try:
        amt = float(value)
        if amt <= 0:
            print("Amount must be greater than 0.")
            return 0.0
        # round to 2 decimals
        return round(amt, 2)
    except ValueError:
        print("Invalid amount. Please enter a numeric value.")
        return 0.0


def balance_inquiry(account: dict) -> None:
    print(f"Available balance: ₹{account['balance']:.2f}")


def deposit(account: dict, accounts: Dict[str, dict], acc_num: str) -> None:
    amt = get_positive_amount("Enter deposit amount: ₹")
    if amt <= 0:
        return
    account["balance"] = round(account["balance"] + amt, 2)
    save_accounts(accounts)
    print(f"Deposit successful. New balance: ₹{account['balance']:.2f}")


def withdraw(account: dict, accounts: Dict[str, dict], acc_num: str) -> None:
    amt = get_positive_amount("Enter withdrawal amount: ₹")
    if amt <= 0:
        return
    if amt > account["balance"]:
        print("Insufficient funds. Withdrawal cancelled.")
        return
    account["balance"] = round(account["balance"] - amt, 2)
    save_accounts(accounts)
    print(f"Please collect your cash. New balance: ₹{account['balance']:.2f}")


def change_pin(account: dict, accounts: Dict[str, dict], acc_num: str) -> None:
    current = input_pin("Enter current PIN: ")
    if sha256_hash(current) != account["pin_hash"]:
        print("Current PIN incorrect. Aborting PIN change.")
        return
    new_pin = input_pin("Enter new PIN (4-8 digits recommended): ")
    if len(new_pin) < 4:
        print("New PIN too short. Use at least 4 characters/digits.")
        return
    confirm = input_pin("Confirm new PIN: ")
    if new_pin != confirm:
        print("PIN confirmation does not match. Aborting.")
        return
    account["pin_hash"] = sha256_hash(new_pin)
    save_accounts(accounts)
    print("PIN changed successfully.")


def account_session(acc_num: str, accounts: Dict[str, dict]) -> None:
    account = accounts[acc_num]
    while True:
        show_menu()
        choice = input("Choose an option (1-5): ").strip()
        if choice == "1":
            balance_inquiry(account)
        elif choice == "2":
            deposit(account, accounts, acc_num)
        elif choice == "3":
            withdraw(account, accounts, acc_num)
        elif choice == "4":
            change_pin(account, accounts, acc_num)
        elif choice == "5":
            print("Logging out. Thank you!")
            break
        else:
            print("Invalid choice. Please select 1-5.")


def main():
    print("=== Welcome to the Python ATM Simulator ===")
    accounts = load_accounts()

    while True:
        print("\nPlease log in to continue.")
        acc_num = authenticate(accounts)
        if acc_num:
            account_session(acc_num, accounts)

        again = input("Do you want to perform another login? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            print("Goodbye.")
            break


if __name__ == "__main__":
    main()
