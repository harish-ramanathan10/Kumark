"""Instructor accounts and sign-in.

Passwords are stored only as salted PBKDF2-SHA256 hashes. Signing in gives the
browser a random session token in an HttpOnly cookie; the database keeps only
a SHA-256 of it. Sessions last 30 days and renew themselves while in use, so
the station stays signed in.
"""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import time

from . import db

SESSION_DAYS = 30
COOKIE = "kumark_session"
ITERATIONS = 240_000
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthError(RuntimeError):
    pass


def _hash_password(password: str, salt: bytes | None = None, iterations: int = ITERATIONS) -> str:
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${dk.hex()}"


def _check_password(password: str, stored: str) -> bool:
    try:
        algo, it, salt, digest = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), int(it))
        return hmac.compare_digest(dk.hex(), digest)
    except (ValueError, TypeError):
        return False


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def public(acc: dict | None) -> dict | None:
    if not acc:
        return None
    return {"id": acc["id"], "name": acc["name"], "email": acc["email"], "initials": initials(acc["name"])}


def initials(name: str) -> str:
    parts = [p for p in re.split(r"\s+", name.strip()) if p]
    return ("".join(p[0] for p in parts[:2]) or "?").upper()


def has_accounts() -> bool:
    return bool(db.one("SELECT id FROM account LIMIT 1"))


def _validate(name: str, email: str, password: str) -> tuple[str, str]:
    name, email = (name or "").strip(), (email or "").strip().lower()
    if not name:
        raise AuthError("Enter your name")
    if len(name) > 60:
        raise AuthError("That name is too long")
    if not _EMAIL.match(email) or len(email) > 120:
        raise AuthError("Enter a valid email address")
    if len(password or "") < 8:
        raise AuthError("Use a password of at least 8 characters")
    if len(password) > 200:
        raise AuthError("That password is too long")
    return name, email


def create_account(name: str, email: str, password: str) -> dict:
    name, email = _validate(name, email, password)
    if db.one("SELECT id FROM account WHERE email=?", (email,)):
        raise AuthError("An account with that email already exists. Sign in instead.")
    aid = db.insert("account", {"email": email, "name": name, "pw_hash": _hash_password(password), "created_at": time.time()})
    return db.one("SELECT * FROM account WHERE id=?", (aid,))


def sign_in(email: str, password: str) -> tuple[dict, str]:
    email = (email or "").strip().lower()
    acc = db.one("SELECT * FROM account WHERE email=?", (email,))
    if not acc or not _check_password(password or "", acc["pw_hash"]):
        time.sleep(0.4)  # slow down guessing
        raise AuthError("That email and password don't match")
    return acc, start_session(acc["id"])


def start_session(account_id: int) -> str:
    token = secrets.token_urlsafe(32)
    now = time.time()
    db.insert("session", {"token_hash": _token_hash(token), "account_id": account_id, "created_at": now,
                          "expires_at": now + SESSION_DAYS * 86400})
    db.run("UPDATE account SET last_login=? WHERE id=?", (now, account_id))
    db.run("DELETE FROM session WHERE expires_at<?", (now,))
    return token


def account_for(token: str | None) -> dict | None:
    if not token:
        return None
    row = db.one("SELECT s.token_hash, s.expires_at, a.* FROM session s JOIN account a ON a.id=s.account_id WHERE s.token_hash=?",
                 (_token_hash(token),))
    now = time.time()
    if not row or row["expires_at"] < now:
        return None
    if row["expires_at"] - now < (SESSION_DAYS - 1) * 86400:  # keep it rolling, at most once a day
        db.run("UPDATE session SET expires_at=? WHERE token_hash=?", (now + SESSION_DAYS * 86400, row["token_hash"]))
    return row


def sign_out(token: str | None) -> None:
    if token:
        db.run("DELETE FROM session WHERE token_hash=?", (_token_hash(token),))


def update_account(acc: dict, data: dict) -> dict:
    changes = {}
    if "name" in data:
        name = str(data["name"]).strip()
        if not name or len(name) > 60:
            raise AuthError("Enter your name")
        changes["name"] = name
    if data.get("new_password"):
        if not _check_password(str(data.get("current_password") or ""), acc["pw_hash"]):
            raise AuthError("Your current password isn't right")
        if len(str(data["new_password"])) < 8:
            raise AuthError("Use a password of at least 8 characters")
        changes["pw_hash"] = _hash_password(str(data["new_password"]))
    db.update("account", acc["id"], changes)
    if "pw_hash" in changes:  # sign out every other browser
        db.run("DELETE FROM session WHERE account_id=? AND token_hash<>?", (acc["id"], acc.get("token_hash") or ""))
    return db.one("SELECT * FROM account WHERE id=?", (acc["id"],))
