# 💳 ATM Simulator (Python Console App)

A console-based **ATM Simulator** built in Python.  
It allows users to log in securely, check balances, deposit or withdraw money, and manage their PIN — all with proper validation and error handling.

---

## 🚀 Key Features

✅ **User Authentication**
- Login with account number and PIN  
- 3 failed attempts lock the account  
- PINs are hashed (SHA-256) for security  

✅ **Core Banking Operations**
- 💰 Balance Inquiry  
- 💵 Deposit (validated)  
- 💸 Withdrawal (with overdraft prevention)  
- 🔄 Change PIN (with confirmation)

✅ **Error Handling & Validation**
- Prevents invalid or negative deposits/withdrawals  
- Detects and handles file corruption safely  
- Automatically creates a sample account file on first run  

✅ **Data Persistence**
- Stores user data in a local `accounts.json` file  
- Updates balances and PINs automatically after each transaction  

✅ **Cross-Platform Compatibility**
- Works on Windows, macOS, and Linux  
- Detects VS Code terminal automatically and adjusts input method  

---

## 🧰 Requirements

- Python 3.7 or higher  
- No external libraries required (uses only Python standard library)

---

## 🪄 Setup & Run Instructions

### 1. Clone or Download
Create a folder (for example):
```bash
mkdir atm_simulator
cd atm_simulator
