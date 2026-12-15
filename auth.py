"""Authentication, registration, password recovery, profile updates, and session management."""

from __future__ import annotations

import re
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from config import LEVELS
from database import get_connection, hash_secret, utc_now_str, verify_secret

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
USERNAME_REGEX = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")


def validate_email(email: str) -> tuple[bool, str]:
    """Validate email format strictly while supporting standard and local domains."""
    cleaned = (email or "").strip().lower()
    if not cleaned:
        return False, "Please enter your email address."
    if " " in cleaned:
        return False, "Email address must not contain spaces."
    if cleaned.count("@") != 1:
        return False, "Please enter a valid email address (for example, student@example.com)."
    local, domain = cleaned.split("@", 1)
    if not local or not domain or local.startswith(".") or local.endswith(".") or ".." in local:
        return False, "Please enter a valid email address."
    if ".." in domain or domain.startswith(".") or domain.endswith(".") or "." not in domain:
        return False, "Please enter a valid email domain (for example, gmail.com)."
    if not EMAIL_REGEX.match(cleaned):
        return False, "Please enter a valid email address."
    return True, cleaned


def register_student(
    username: str,
    email: str,
    full_name: str,
    password: str,
    confirm_password: str,
    current_level: str,
    daily_goal_minutes: int,
    security_question: str,
    security_answer: str,
    db_path: Path | None = None,
) -> tuple[bool, str]:
    """Validate inputs and register a new student account securely in SQLite."""
    username = (username or "").strip().lower()
    email_raw = (email or "").strip().lower()
    full_name = (full_name or "").strip()
    security_answer_clean = (security_answer or "").strip().lower()

    if not full_name or len(full_name) < 2:
        return False, "Please enter your full name (at least 2 characters)."
    if not username:
        return False, "Please enter a username."
    if not USERNAME_REGEX.match(username):
        return False, "Username must be 3–32 characters using only letters, numbers, underscores, dots, or hyphens (no spaces)."
    email_ok, email_or_err = validate_email(email_raw)
    if not email_ok:
        return False, email_or_err
    email = email_or_err
    if not password or not password.strip() or len(password) < 6:
        return False, "Password must be at least 6 characters long and not blank."
    if password != confirm_password:
        return False, "Passwords do not match."
    if current_level not in LEVELS:
        current_level = "Beginner"
    if not security_answer_clean:
        return False, "Please provide an answer to the security question for password recovery."

    now = utc_now_str()
    with get_connection(db_path) as conn:
        dup = conn.execute(
            "SELECT username, email FROM users WHERE LOWER(TRIM(username)) = ? OR LOWER(TRIM(email)) = ?",
            (username, email),
        ).fetchone()
        if dup:
            if (dup["username"] or "").strip().lower() == username:
                return False, "That username is already taken. Please choose another."
            return False, "An account with this email already exists."

        cur = conn.execute(
            """
            INSERT INTO users (username, email, full_name, password_hash, role, security_question, security_answer_hash, is_active, created_at)
            VALUES (?, ?, ?, ?, 'student', ?, ?, 1, ?)
            """,
            (
                username,
                email,
                full_name,
                hash_secret(password),
                security_question,
                hash_secret(security_answer_clean),
                now,
            ),
        )
        user_id = int(cur.lastrowid)
        conn.execute(
            """
            INSERT INTO student_profiles (user_id, current_level, daily_goal_minutes, daily_xp_goal, tamil_support, bio)
            VALUES (?, ?, ?, 100, 1, '')
            """,
            (user_id, current_level, max(5, min(240, int(daily_goal_minutes)))),
        )

    return True, "Account created successfully! You can now log in."


def login_user(identifier: str, password: str, db_path: Path | None = None) -> tuple[bool, str, dict[str, Any] | None]:
    """Authenticate by username or email and create a secure DB session token."""
    ident = (identifier or "").strip().lower()
    if not ident:
        return False, "Please enter your username or email address.", None
    if not password:
        return False, "Please enter your password.", None
    if "@" in ident:
        email_ok, email_or_err = validate_email(ident)
        if not email_ok:
            return False, email_or_err, None
        ident = email_or_err

    with get_connection(db_path) as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE LOWER(TRIM(username)) = ? OR LOWER(TRIM(email)) = ?",
            (ident, ident),
        ).fetchone()
        if not user:
            return (
                False,
                "No account found for that username or email. Please check for typos or register a new account first.",
                None,
            )
        if int(user["is_active"]) != 1:
            return False, "This account has been deactivated. Please contact an administrator.", None
        stored_hash = user["password_hash"]
        if not stored_hash or "$" not in str(stored_hash):
            return (
                False,
                "Stored password hash is invalid for this account. Please reset your password in 'Forgot Password'.",
                None,
            )
        if not verify_secret(password, stored_hash):
            return (
                False,
                "Incorrect password for this account. Please check Caps Lock and try again, or use 'Forgot Password'.",
                None,
            )

        token = secrets.token_urlsafe(32)
        now_dt = datetime.now()
        now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
        expires_str = (now_dt + timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")

        conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now_str, user["id"]))
        conn.execute(
            "INSERT INTO user_sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (token, user["id"], now_str, expires_str),
        )

        profile = conn.execute("SELECT * FROM student_profiles WHERE user_id = ?", (user["id"],)).fetchone()
        session_payload = {
            "token": token,
            "user_id": int(user["id"]),
            "username": user["username"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "profile": dict(profile) if profile else {},
        }
        return True, f"Welcome back, {user['full_name']}!", session_payload


def validate_session_token(token: str | None, db_path: Path | None = None) -> dict[str, Any] | None:
    """Validate an active session token against SQLite and return refreshed user context."""
    if not token:
        return None
    now_str = utc_now_str()
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT s.token, s.expires_at, u.id AS user_id, u.username, u.email, u.full_name, u.role, u.is_active
            FROM user_sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ?
            """,
            (token,),
        ).fetchone()
        if not row or int(row["is_active"]) != 1 or row["expires_at"] < now_str:
            conn.execute("DELETE FROM user_sessions WHERE token = ?", (token,))
            return None
        profile = conn.execute("SELECT * FROM student_profiles WHERE user_id = ?", (row["user_id"],)).fetchone()
        return {
            "token": row["token"],
            "user_id": int(row["user_id"]),
            "username": row["username"],
            "email": row["email"],
            "full_name": row["full_name"],
            "role": row["role"],
            "profile": dict(profile) if profile else {},
        }


def logout_user(token: str | None, db_path: Path | None = None) -> None:
    if not token:
        return
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM user_sessions WHERE token = ?", (token,))


def get_security_question_for_user(identifier: str, db_path: Path | None = None) -> tuple[bool, str]:
    ident = (identifier or "").strip().lower()
    if not ident:
        return False, "Please enter your username or email."
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT security_question FROM users WHERE LOWER(TRIM(username)) = ? OR LOWER(TRIM(email)) = ?",
            (ident, ident),
        ).fetchone()
        if not row:
            return False, "No account found with that username or email."
        return True, row["security_question"]


def reset_password_with_security_answer(
    identifier: str,
    security_answer: str,
    new_password: str,
    confirm_password: str,
    db_path: Path | None = None,
) -> tuple[bool, str]:
    ident = (identifier or "").strip().lower()
    ans = (security_answer or "").strip().lower()
    if not new_password or not new_password.strip() or len(new_password) < 6:
        return False, "New password must be at least 6 characters long and not blank."
    if new_password != confirm_password:
        return False, "New passwords do not match."

    with get_connection(db_path) as conn:
        user = conn.execute(
            "SELECT id, security_answer_hash FROM users WHERE LOWER(TRIM(username)) = ? OR LOWER(TRIM(email)) = ?",
            (ident, ident),
        ).fetchone()
        if not user:
            return False, "Account not found."
        if not verify_secret(ans, user["security_answer_hash"]):
            return False, "Incorrect security answer."
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_secret(new_password), user["id"]))
        conn.execute("DELETE FROM user_sessions WHERE user_id = ?", (user["id"],))
        return True, "Password reset successfully! Please log in with your new password."


def update_student_profile(
    user_id: int,
    full_name: str,
    email: str,
    current_level: str,
    daily_goal_minutes: int,
    daily_xp_goal: int,
    tamil_support: bool,
    bio: str,
    db_path: Path | None = None,
) -> tuple[bool, str]:
    full_name = (full_name or "").strip()
    if len(full_name) < 2:
        return False, "Full name must be at least 2 characters."
    email_ok, email_or_err = validate_email(email)
    if not email_ok:
        return False, email_or_err
    email = email_or_err

    with get_connection(db_path) as conn:
        dup = conn.execute(
            "SELECT id FROM users WHERE LOWER(TRIM(email)) = ? AND id != ?",
            (email, user_id),
        ).fetchone()
        if dup:
            return False, "That email is already linked to another account."
        conn.execute("UPDATE users SET full_name = ?, email = ? WHERE id = ?", (full_name, email, user_id))
        conn.execute(
            """
            UPDATE student_profiles
            SET current_level = ?, daily_goal_minutes = ?, daily_xp_goal = ?, tamil_support = ?, bio = ?
            WHERE user_id = ?
            """,
            (
                current_level if current_level in LEVELS else "Beginner",
                max(5, min(240, int(daily_goal_minutes))),
                max(20, min(1000, int(daily_xp_goal))),
                1 if tamil_support else 0,
                (bio or "").strip()[:500],
                user_id,
            ),
        )
    return True, "Profile updated successfully."


def change_user_password(
    user_id: int,
    current_password: str,
    new_password: str,
    confirm_password: str,
    db_path: Path | None = None,
) -> tuple[bool, str]:
    if len(new_password or "") < 6:
        return False, "New password must be at least 6 characters long."
    if new_password != confirm_password:
        return False, "New passwords do not match."
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row or not verify_secret(current_password, row["password_hash"]):
            return False, "Current password is incorrect."
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_secret(new_password), user_id))
    return True, "Password changed successfully."


def get_or_create_default_student_session(db_path: Path | None = None) -> dict[str, Any]:
    """Return the active student workspace session directly without requiring login/registration."""
    with get_connection(db_path) as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE role = 'student' AND is_active = 1 ORDER BY id ASC LIMIT 1"
        ).fetchone()
        if not user:
            now = utc_now_str()
            cur = conn.execute(
                """
                INSERT INTO users (username, email, full_name, password_hash, role, security_question, security_answer_hash, is_active, created_at, last_login)
                VALUES (?, ?, ?, ?, 'student', ?, ?, 1, ?, ?)
                """,
                (
                    "learner",
                    "learner@speakpro.local",
                    "SpeakPro Student",
                    hash_secret("speakpro_local_profile"),
                    "What is the name of your first school?",
                    hash_secret("speakpro"),
                    now,
                    now,
                ),
            )
            uid = int(cur.lastrowid)
            conn.execute(
                """
                INSERT OR IGNORE INTO student_profiles (user_id, current_level, daily_goal_minutes, daily_xp_goal, tamil_support, bio)
                VALUES (?, 'Beginner', 20, 100, 1, '')
                """,
                (uid,),
            )
            user = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()

        profile = conn.execute("SELECT * FROM student_profiles WHERE user_id = ?", (user["id"],)).fetchone()
        if not profile:
            conn.execute(
                """
                INSERT INTO student_profiles (user_id, current_level, daily_goal_minutes, daily_xp_goal, tamil_support, bio)
                VALUES (?, 'Beginner', 20, 100, 1, '')
                """,
                (user["id"],),
            )
            profile = conn.execute("SELECT * FROM student_profiles WHERE user_id = ?", (user["id"],)).fetchone()

        return {
            "token": "",
            "user_id": int(user["id"]),
            "username": user["username"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "profile": dict(profile) if profile else {},
        }
