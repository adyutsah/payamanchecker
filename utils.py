"""
utils.py
--------
Shared utility functions for the Payaman Blueprint application.

Centralizes:
  - Password hashing (hashlib / SHA-256)
  - Filesystem-safe filename generation per user email
  - Robust CSV loading (auto-creates default templates if a file is
    missing or empty, so the rest of the app never has to deal with
    FileNotFoundError / EmptyDataError)
  - CSV writing helpers for the users table, per-user finances table,
    and per-user transaction ledger

Every page in views/ imports this module rather than talking to the
filesystem directly, which keeps the CSV schema in one place.
"""

import os
import hashlib
from datetime import datetime

import pandas as pd

# ---------------------------------------------------------------------------
# PATH CONSTANTS
# ---------------------------------------------------------------------------
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.csv")

# Canonical column sets — kept as constants so every function that touches
# these files agrees on the schema.
USER_COLUMNS = ["name", "email", "password_hash", "created_at"]
FINANCE_COLUMNS = [
    "monthly_income", "liquid_savings", "investments",
    "other_assets", "target_goal", "growth_rate", "updated_at",
]
LEDGER_COLUMNS = ["date", "type", "category", "amount", "logged_at"]


def ensure_data_dir():
    """Create the /data directory on first run if it doesn't exist yet."""
    os.makedirs(DATA_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# SECURITY HELPERS
# ---------------------------------------------------------------------------
def hash_password(password: str) -> str:
    """Return a SHA-256 hex digest of the given plaintext password.

    NOTE: SHA-256 without a per-user salt is acceptable for a lightweight,
    local-CSV hobby/portfolio tool like this one, but is NOT recommended
    for a real production system handling sensitive data — a proper
    system should use bcrypt/argon2 with per-user salts.
    """
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def sanitize_email(email: str) -> str:
    """Convert an email address into a filesystem-safe token.

    e.g. 'adyuts@example.com' -> 'adyuts_at_example_dot_com'
    Used to build per-user CSV filenames.
    """
    return email.strip().lower().replace("@", "_at_").replace(".", "_dot_")


def get_finances_path(email: str) -> str:
    return os.path.join(DATA_DIR, f"{sanitize_email(email)}_finances.csv")


def get_ledger_path(email: str) -> str:
    return os.path.join(DATA_DIR, f"{sanitize_email(email)}_ledger.csv")


# ---------------------------------------------------------------------------
# USERS TABLE (users.csv) — shared across all users
# ---------------------------------------------------------------------------
def load_users() -> pd.DataFrame:
    """Load users.csv, transparently creating an empty template if it's
    missing or corrupted/empty."""
    ensure_data_dir()
    if not os.path.exists(USERS_FILE):
        df = pd.DataFrame(columns=USER_COLUMNS)
        df.to_csv(USERS_FILE, index=False)
        return df
    try:
        df = pd.read_csv(USERS_FILE)
        if df.empty and list(df.columns) == []:
            raise pd.errors.EmptyDataError
        # Backfill any columns that might be missing from an older schema
        for col in USER_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df
    except pd.errors.EmptyDataError:
        df = pd.DataFrame(columns=USER_COLUMNS)
        df.to_csv(USERS_FILE, index=False)
        return df


def save_users(df: pd.DataFrame):
    """Persist the full users table back to disk."""
    ensure_data_dir()
    df.to_csv(USERS_FILE, index=False)


# ---------------------------------------------------------------------------
# PER-USER FINANCES TABLE ({email}_finances.csv) — single-row profile
# ---------------------------------------------------------------------------
def load_finances(email: str) -> pd.DataFrame:
    """Load a user's financial profile (set in the Financial Profile page).

    Always returns a single-row DataFrame. If the file is missing or
    empty, a zeroed-out default template is created and returned so
    downstream pages never have to special-case a "no data yet" state.
    """
    ensure_data_dir()
    path = get_finances_path(email)

    default_row = {
        "monthly_income": 0.0,
        "liquid_savings": 0.0,
        "investments": 0.0,
        "other_assets": 0.0,
        "target_goal": 0.0,
        "growth_rate": 8.0,
        "updated_at": datetime.now().isoformat(),
    }

    if not os.path.exists(path):
        df = pd.DataFrame([default_row])
        df.to_csv(path, index=False)
        return df

    try:
        df = pd.read_csv(path)
        if df.empty:
            raise pd.errors.EmptyDataError
        # Backfill any missing columns (e.g. schema upgraded later)
        for col in FINANCE_COLUMNS:
            if col not in df.columns:
                df[col] = default_row[col]
        return df.head(1)  # profile is always exactly one row
    except pd.errors.EmptyDataError:
        df = pd.DataFrame([default_row])
        df.to_csv(path, index=False)
        return df


def save_finances(email: str, data: dict):
    """Overwrite the user's finances CSV with a fresh single-row profile."""
    ensure_data_dir()
    path = get_finances_path(email)
    data = dict(data)  # don't mutate caller's dict
    data["updated_at"] = datetime.now().isoformat()
    df = pd.DataFrame([data])
    df.to_csv(path, index=False)


# ---------------------------------------------------------------------------
# PER-USER LEDGER TABLE ({email}_ledger.csv) — append-only transaction log
# ---------------------------------------------------------------------------
def load_ledger(email: str) -> pd.DataFrame:
    """Load a user's transaction ledger, creating an empty templated CSV
    if none exists yet."""
    ensure_data_dir()
    path = get_ledger_path(email)

    if not os.path.exists(path):
        df = pd.DataFrame(columns=LEDGER_COLUMNS)
        df.to_csv(path, index=False)
        return df

    try:
        df = pd.read_csv(path)
        if df.empty and list(df.columns) == []:
            raise pd.errors.EmptyDataError
        for col in LEDGER_COLUMNS:
            if col not in df.columns:
                df[col] = None
        return df
    except pd.errors.EmptyDataError:
        df = pd.DataFrame(columns=LEDGER_COLUMNS)
        df.to_csv(path, index=False)
        return df


def append_ledger_entry(email: str, txn_date, txn_type: str, category: str, amount: float) -> pd.DataFrame:
    """Append one transaction row to the user's ledger CSV and return the
    updated DataFrame."""
    ensure_data_dir()
    path = get_ledger_path(email)
    df = load_ledger(email)

    new_row = {
        "date": txn_date,
        "type": txn_type,
        "category": category,
        "amount": amount,
        "logged_at": datetime.now().isoformat(),
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(path, index=False)
    return df
