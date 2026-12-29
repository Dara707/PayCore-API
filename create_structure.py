
from pathlib import Path

# Project directory structure
folders = [
    "app/core",
    "app/database",
    "app/models",
    "app/schemas",
    "app/routes",
    "app/services",
    "tests",
    "migrations",
]

# Files to create
files = [
    "app/__init__.py",
    "app/main.py",

    "app/core/config.py",
    "app/core/security.py",

    "app/database/connection.py",
    "app/database/base.py",

    "app/models/user.py",
    "app/models/wallet.py",
    "app/models/transaction.py",
    "app/models/ledger.py",
    "app/models/idempotency.py",

    "app/schemas/user.py",
    "app/schemas/wallet.py",
    "app/schemas/transaction.py",

    "app/routes/auth.py",
    "app/routes/wallets.py",
    "app/routes/transfers.py",

    "app/services/wallet_service.py",
    "app/services/transfer_service.py",
    "app/services/ledger_service.py",

    ".env",
    ".env.example",
    ".gitignore",
    "requirements.txt",
    "README.md",
]

# Create folders
for folder in folders:
    Path(folder).mkdir(parents=True, exist_ok=True)

# Create files
for file in files:
    path = Path(file)
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        path.touch()

print("PayCore project structure created successfully!")
