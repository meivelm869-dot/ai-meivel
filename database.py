"""SQLite database layer, schema initialization, seeding, and data access helpers for SpeakPro AI."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from config import (
    ADMIN_BOOTSTRAP_EMAIL,
    ADMIN_BOOTSTRAP_PASSWORD,
    ADMIN_BOOTSTRAP_USERNAME,
    BADGE_DEFINITIONS,
    DB_PATH,
    LESSONS_DIR,
)
from utils.scoring import calculate_percentage, compute_level_from_xp
from utils.seed_data import LESSONS_SEED, LISTENING_SEED, QUESTIONS_SEED, VIDEO_LESSONS_SEED


def utc_now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today_str() -> str:
    return date.today().isoformat()


def hash_secret(secret: str) -> str:
    """Hash a password or security answer with PBKDF2-HMAC-SHA256 and a random 16-byte salt."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", secret.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    return f"{salt}${digest}"


def verify_secret(secret: str, stored_hash: str) -> bool:
    """Verify a password or security answer in constant time."""
    if not secret or not stored_hash or not isinstance(stored_hash, str):
        return False
    stored_clean = stored_hash.strip()
    if "$" not in stored_clean:
        return False
    salt, expected = stored_clean.split("$", 1)
    if not salt or not expected:
        return False
    candidate = hashlib.pbkdf2_hmac("sha256", secret.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    return hmac.compare_digest(candidate, expected)


@contextmanager
def get_connection(db_path: Path | None = None):
    """Provide a transactional SQLite connection with foreign keys enabled."""
    target = db_path or DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    """Create all tables if missing and seed initial curriculum and bootstrap admin."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'student',
                security_question TEXT NOT NULL,
                security_answer_hash TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                last_login TEXT
            );

            CREATE TABLE IF NOT EXISTS student_profiles (
                user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
                current_level TEXT NOT NULL DEFAULT 'Beginner',
                daily_goal_minutes INTEGER NOT NULL DEFAULT 20,
                daily_xp_goal INTEGER NOT NULL DEFAULT 100,
                tamil_support INTEGER NOT NULL DEFAULT 1,
                bio TEXT NOT NULL DEFAULT '',
                streak_days INTEGER NOT NULL DEFAULT 0,
                last_activity_date TEXT
            );

            CREATE TABLE IF NOT EXISTS user_sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                module_order INTEGER NOT NULL DEFAULT 1,
                title TEXT NOT NULL,
                objectives_json TEXT NOT NULL,
                explanation TEXT NOT NULL,
                tamil_explanation TEXT NOT NULL,
                examples_json TEXT NOT NULL,
                practice_json TEXT NOT NULL,
                xp_reward INTEGER NOT NULL DEFAULT 50,
                created_by INTEGER,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lesson_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
                completed INTEGER NOT NULL DEFAULT 0,
                practice_score REAL NOT NULL DEFAULT 0,
                completed_at TEXT,
                UNIQUE(user_id, lesson_id)
            );

            CREATE TABLE IF NOT EXISTS listening_lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                transcript TEXT NOT NULL,
                tamil_summary TEXT NOT NULL DEFAULT '',
                audio_path TEXT NOT NULL DEFAULT '',
                questions_json TEXT NOT NULL,
                xp_reward INTEGER NOT NULL DEFAULT 40,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS listening_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                listening_id INTEGER NOT NULL REFERENCES listening_lessons(id) ON DELETE CASCADE,
                obtained_marks REAL NOT NULL,
                total_marks REAL NOT NULL,
                percentage REAL NOT NULL,
                completed_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                level TEXT NOT NULL,
                question_type TEXT NOT NULL,
                question_text TEXT NOT NULL,
                passage TEXT NOT NULL DEFAULT '',
                options_json TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                explanation TEXT NOT NULL,
                marks INTEGER NOT NULL DEFAULT 1,
                is_ai_generated INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                test_category TEXT NOT NULL,
                level TEXT NOT NULL,
                total_marks REAL NOT NULL,
                obtained_marks REAL NOT NULL,
                percentage REAL NOT NULL,
                time_taken_seconds INTEGER NOT NULL DEFAULT 0,
                details_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS speaking_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                session_type TEXT NOT NULL,
                topic TEXT NOT NULL,
                transcript TEXT NOT NULL DEFAULT '',
                duration_minutes REAL NOT NULL DEFAULT 0,
                fluency_score REAL,
                grammar_score REAL,
                vocabulary_score REAL,
                pronunciation_score REAL,
                sentence_score REAL,
                feedback TEXT NOT NULL DEFAULT '',
                slot_period TEXT NOT NULL DEFAULT '',
                scheduled_date TEXT NOT NULL DEFAULT '',
                scheduled_time TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'completed',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                badge_code TEXT NOT NULL,
                badge_name TEXT NOT NULL,
                description TEXT NOT NULL,
                icon TEXT NOT NULL,
                earned_at TEXT NOT NULL,
                UNIQUE(user_id, badge_code)
            );

            CREATE TABLE IF NOT EXISTS xp_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                source TEXT NOT NULL,
                points INTEGER NOT NULL,
                description TEXT NOT NULL,
                earned_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'General',
                content TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS video_lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                video_source TEXT NOT NULL,
                transcript TEXT NOT NULL,
                questions_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS learning_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                goal_title TEXT NOT NULL,
                target_type TEXT NOT NULL,
                target_value INTEGER NOT NULL,
                current_value INTEGER NOT NULL DEFAULT 0,
                due_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS daily_challenge_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                challenge_date TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                xp_awarded INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(user_id, challenge_date)
            );

            CREATE TABLE IF NOT EXISTS student_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                rating INTEGER NOT NULL,
                category TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                level TEXT NOT NULL,
                certificate_code TEXT NOT NULL,
                issued_at TEXT NOT NULL,
                UNIQUE(user_id, level)
            );
            """
        )

        _seed_initial_data(conn)


def _seed_initial_data(conn: sqlite3.Connection) -> None:
    now = utc_now_str()

    # Bootstrap admin user if none exists
    admin_exists = conn.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1").fetchone()
    if not admin_exists:
        cur = conn.execute(
            """
            INSERT INTO users (username, email, full_name, password_hash, role, security_question, security_answer_hash, created_at)
            VALUES (?, ?, ?, ?, 'admin', ?, ?, ?)
            """,
            (
                ADMIN_BOOTSTRAP_USERNAME.lower(),
                ADMIN_BOOTSTRAP_EMAIL.lower(),
                "Academy Administrator",
                hash_secret(ADMIN_BOOTSTRAP_PASSWORD),
                "What is the name of your first school?",
                hash_secret("speakpro"),
                now,
            ),
        )
        admin_id = cur.lastrowid
        conn.execute(
            """
            INSERT INTO student_profiles (user_id, current_level, daily_goal_minutes, daily_xp_goal, tamil_support, bio)
            VALUES (?, 'Advanced', 30, 150, 1, 'Platform Administrator')
            """,
            (admin_id,),
        )

    # Seed lessons
    if conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0] == 0:
        for item in LESSONS_SEED:
            conn.execute(
                """
                INSERT INTO lessons (level, module_order, title, objectives_json, explanation, tamil_explanation, examples_json, practice_json, xp_reward, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["level"],
                    item["module_order"],
                    item["title"],
                    json.dumps(item["objectives"], ensure_ascii=False),
                    item["explanation"],
                    item["tamil_explanation"],
                    json.dumps(item["examples"], ensure_ascii=False),
                    json.dumps(item["practice_activities"], ensure_ascii=False),
                    item["xp_reward"],
                    now,
                ),
            )
        # Export structured curriculum snapshot to data/lessons/curriculum.json
        LESSONS_DIR.mkdir(parents=True, exist_ok=True)
        (LESSONS_DIR / "curriculum.json").write_text(
            json.dumps(LESSONS_SEED, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    # Seed listening lessons
    if conn.execute("SELECT COUNT(*) FROM listening_lessons").fetchone()[0] == 0:
        for item in LISTENING_SEED:
            conn.execute(
                """
                INSERT INTO listening_lessons (level, category, title, transcript, tamil_summary, audio_path, questions_json, xp_reward, created_at)
                VALUES (?, ?, ?, ?, ?, '', ?, ?, ?)
                """,
                (
                    item["level"],
                    item["category"],
                    item["title"],
                    item["transcript"],
                    item["tamil_summary"],
                    json.dumps(item["questions"], ensure_ascii=False),
                    item["xp_reward"],
                    now,
                ),
            )

    # Seed verified exam questions
    if conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0] == 0:
        for q in QUESTIONS_SEED:
            conn.execute(
                """
                INSERT INTO questions (category, level, question_type, question_text, passage, options_json, correct_answer, explanation, marks, is_ai_generated, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    q["category"],
                    q["level"],
                    q["question_type"],
                    q["question_text"],
                    q.get("passage", ""),
                    json.dumps(q.get("options", []), ensure_ascii=False),
                    q["correct_answer"],
                    q["explanation"],
                    q.get("marks", 1),
                    now,
                ),
            )

    # Seed video lessons
    if conn.execute("SELECT COUNT(*) FROM video_lessons").fetchone()[0] == 0:
        for v in VIDEO_LESSONS_SEED:
            conn.execute(
                """
                INSERT INTO video_lessons (level, category, title, description, video_source, transcript, questions_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    v["level"],
                    v["category"],
                    v["title"],
                    v["description"],
                    v["video_source"],
                    v["transcript"],
                    json.dumps(v["questions"], ensure_ascii=False),
                    now,
                ),
            )


# ==================== XP, STREAK & ACHIEVEMENTS ====================

def award_xp_and_update_streak(
    user_id: int,
    source: str,
    points: int,
    description: str,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Record XP earned, update daily learning streak, sync active goals, and unlock eligible badges."""
    now = utc_now_str()
    today = today_str()
    yesterday = (date.today() - timedelta(days=1)).isoformat()

    with get_connection(db_path) as conn:
        if points > 0:
            conn.execute(
                "INSERT INTO xp_points (user_id, source, points, description, earned_at) VALUES (?, ?, ?, ?, ?)",
                (user_id, source, int(points), description, now),
            )

        prof = conn.execute(
            "SELECT streak_days, last_activity_date FROM student_profiles WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if prof:
            last_date = prof["last_activity_date"]
            streak = int(prof["streak_days"] or 0)
            if last_date == today:
                new_streak = max(1, streak)
            elif last_date == yesterday:
                new_streak = streak + 1
            else:
                new_streak = 1
            conn.execute(
                "UPDATE student_profiles SET streak_days = ?, last_activity_date = ? WHERE user_id = ?",
                (new_streak, today, user_id),
            )

        _sync_goal_progress(conn, user_id)
        newly_unlocked = _evaluate_badges_in_conn(conn, user_id)
    return newly_unlocked


def _sync_goal_progress(conn: sqlite3.Connection, user_id: int) -> None:
    """Keep active student learning goals synchronized with actual SQLite counts."""
    total_xp = conn.execute("SELECT COALESCE(SUM(points), 0) FROM xp_points WHERE user_id = ?", (user_id,)).fetchone()[0]
    lessons_done = conn.execute("SELECT COUNT(*) FROM lesson_progress WHERE user_id = ? AND completed = 1", (user_id,)).fetchone()[0]
    speaking_mins = conn.execute("SELECT COALESCE(SUM(duration_minutes), 0) FROM speaking_sessions WHERE user_id = ? AND status = 'completed'", (user_id,)).fetchone()[0]
    tests_done = conn.execute("SELECT COUNT(*) FROM test_results WHERE user_id = ?", (user_id,)).fetchone()[0]

    mapping = {
        "xp": int(total_xp),
        "lessons": int(lessons_done),
        "speaking_minutes": int(round(speaking_mins)),
        "tests": int(tests_done),
    }

    goals = conn.execute("SELECT id, target_type, target_value FROM learning_goals WHERE user_id = ?", (user_id,)).fetchall()
    for g in goals:
        cur_val = mapping.get(g["target_type"], 0)
        new_status = "completed" if cur_val >= int(g["target_value"]) else "active"
        conn.execute(
            "UPDATE learning_goals SET current_value = ?, status = ? WHERE id = ?",
            (cur_val, new_status, g["id"]),
        )


def _evaluate_badges_in_conn(conn: sqlite3.Connection, user_id: int) -> list[dict[str, Any]]:
    """Evaluate all badge rules strictly from real database records and award newly earned badges."""
    existing = {
        r["badge_code"]
        for r in conn.execute("SELECT badge_code FROM achievements WHERE user_id = ?", (user_id,)).fetchall()
    }

    lessons_done = conn.execute(
        "SELECT COUNT(*) FROM lesson_progress WHERE user_id = ? AND completed = 1", (user_id,)
    ).fetchone()[0]
    tests_done = conn.execute(
        "SELECT COUNT(*) FROM test_results WHERE user_id = ?", (user_id,)
    ).fetchone()[0]
    best_grammar = conn.execute(
        "SELECT COALESCE(MAX(percentage), 0) FROM test_results WHERE user_id = ? AND test_category = 'Grammar Test'",
        (user_id,),
    ).fetchone()[0]
    best_vocab = conn.execute(
        "SELECT COALESCE(MAX(percentage), 0) FROM test_results WHERE user_id = ? AND test_category = 'Vocabulary Test'",
        (user_id,),
    ).fetchone()[0]
    perfect_test = conn.execute(
        "SELECT COUNT(*) FROM test_results WHERE user_id = ? AND percentage >= 100", (user_id,)
    ).fetchone()[0]
    perfect_listen = conn.execute(
        "SELECT COUNT(*) FROM listening_progress WHERE user_id = ? AND percentage >= 100", (user_id,)
    ).fetchone()[0]
    listen_stats = conn.execute(
        "SELECT COUNT(*) AS cnt, COALESCE(AVG(percentage), 0) AS avg_pct FROM listening_progress WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    speaking_cnt = conn.execute(
        "SELECT COUNT(*) FROM speaking_sessions WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()[0]
    roleplay_cnt = conn.execute(
        "SELECT COUNT(*) FROM speaking_sessions WHERE user_id = ? AND session_type = 'roleplay' AND status = 'completed'",
        (user_id,),
    ).fetchone()[0]
    total_xp = conn.execute(
        "SELECT COALESCE(SUM(points), 0) FROM xp_points WHERE user_id = ?", (user_id,)
    ).fetchone()[0]
    streak_row = conn.execute(
        "SELECT streak_days FROM student_profiles WHERE user_id = ?", (user_id,)
    ).fetchone()
    streak_days = int(streak_row["streak_days"]) if streak_row else 0

    conditions = {
        "first_lesson": lessons_done >= 1,
        "first_test": tests_done >= 1,
        "grammar_master": best_grammar >= 80.0,
        "vocabulary_champion": best_vocab >= 80.0,
        "listening_star": listen_stats["cnt"] >= 3 and listen_stats["avg_pct"] >= 75.0,
        "speaking_explorer": speaking_cnt >= 3,
        "streak_7": streak_days >= 7,
        "comm_expert": total_xp >= 1000 and lessons_done >= 10,
        "perfect_scorer": (perfect_test + perfect_listen) >= 1,
        "roleplay_starter": roleplay_cnt >= 1,
    }

    now = utc_now_str()
    unlocked: list[dict[str, Any]] = []
    for badge in BADGE_DEFINITIONS:
        code = badge["code"]
        if code not in existing and conditions.get(code, False):
            conn.execute(
                """
                INSERT INTO achievements (user_id, badge_code, badge_name, description, icon, earned_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, code, badge["name"], badge["description"], badge["icon"], now),
            )
            unlocked.append(badge)
    return unlocked


# ==================== DASHBOARD & STUDENT STATS ====================

def get_student_dashboard_data(user_id: int, db_path: Path | None = None) -> dict[str, Any]:
    """Return comprehensive real-time dashboard metrics for a logged-in student."""
    with get_connection(db_path) as conn:
        user = dict(conn.execute("SELECT id, username, email, full_name, role, created_at, last_login FROM users WHERE id = ?", (user_id,)).fetchone())
        profile = dict(conn.execute("SELECT * FROM student_profiles WHERE user_id = ?", (user_id,)).fetchone())

        total_xp = int(conn.execute("SELECT COALESCE(SUM(points), 0) FROM xp_points WHERE user_id = ?", (user_id,)).fetchone()[0])
        completed_lessons = int(conn.execute("SELECT COUNT(*) FROM lesson_progress WHERE user_id = ? AND completed = 1", (user_id,)).fetchone()[0])
        total_lessons = int(conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0])

        test_agg = conn.execute(
            """
            SELECT COUNT(*) AS count,
                   COALESCE(SUM(obtained_marks), 0) AS total_obtained,
                   COALESCE(SUM(total_marks), 0) AS total_max,
                   COALESCE(AVG(percentage), 0) AS avg_pct,
                   COALESCE(MAX(percentage), 0) AS max_pct
            FROM test_results WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        speaking_minutes = float(
            conn.execute(
                "SELECT COALESCE(SUM(duration_minutes), 0) FROM speaking_sessions WHERE user_id = ? AND status = 'completed'",
                (user_id,),
            ).fetchone()[0]
        )

        listening_done = int(
            conn.execute(
                "SELECT COUNT(DISTINCT listening_id) FROM listening_progress WHERE user_id = ?",
                (user_id,),
            ).fetchone()[0]
        )
        total_listening = int(conn.execute("SELECT COUNT(*) FROM listening_lessons").fetchone()[0])
        listening_pct = calculate_percentage(listening_done, total_listening)

        badges = [
            dict(r)
            for r in conn.execute(
                "SELECT badge_code, badge_name, description, icon, earned_at FROM achievements WHERE user_id = ? ORDER BY earned_at DESC",
                (user_id,),
            ).fetchall()
        ]

        # Weekly XP activity (last 7 days including today)
        days = [(date.today() - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
        xp_rows = conn.execute(
            "SELECT substr(earned_at, 1, 10) AS day, SUM(points) AS xp FROM xp_points WHERE user_id = ? GROUP BY day",
            (user_id,),
        ).fetchall()
        xp_map = {r["day"]: int(r["xp"]) for r in xp_rows}

        speak_rows = conn.execute(
            "SELECT substr(created_at, 1, 10) AS day, SUM(duration_minutes) AS mins FROM speaking_sessions WHERE user_id = ? AND status = 'completed' GROUP BY day",
            (user_id,),
        ).fetchall()
        speak_map = {r["day"]: round(float(r["mins"]), 1) for r in speak_rows}

        weekly_activity = [
            {"date": d, "xp": xp_map.get(d, 0), "speaking_minutes": speak_map.get(d, 0.0)}
            for d in days
        ]

        today_xp = xp_map.get(today_str(), 0)
        xp_tier, next_tier_xp, next_tier_name = compute_level_from_xp(total_xp)

        overall_pct = calculate_percentage(test_agg["total_obtained"], test_agg["total_max"])

        return {
            "user": user,
            "profile": profile,
            "total_xp": total_xp,
            "today_xp": today_xp,
            "xp_tier": xp_tier,
            "next_tier_xp": next_tier_xp,
            "next_tier_name": next_tier_name,
            "completed_lessons": completed_lessons,
            "total_lessons": total_lessons,
            "test_count": int(test_agg["count"]),
            "total_obtained_marks": round(float(test_agg["total_obtained"]), 2),
            "total_possible_marks": round(float(test_agg["total_max"]), 2),
            "overall_percentage": overall_pct,
            "avg_test_percentage": round(float(test_agg["avg_pct"]), 2),
            "highest_test_percentage": round(float(test_agg["max_pct"]), 2),
            "speaking_minutes": round(speaking_minutes, 1),
            "listening_done": listening_done,
            "total_listening": total_listening,
            "listening_progress_pct": listening_pct,
            "badges": badges,
            "weekly_activity": weekly_activity,
        }


# ==================== LESSONS ====================

def get_lessons(level: str | None = None, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        if level:
            rows = conn.execute(
                "SELECT * FROM lessons WHERE level = ? ORDER BY module_order ASC, id ASC", (level,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM lessons ORDER BY CASE level WHEN 'Beginner' THEN 1 WHEN 'Intermediate' THEN 2 ELSE 3 END, module_order ASC, id ASC"
            ).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["objectives"] = json.loads(d["objectives_json"])
            d["examples"] = json.loads(d["examples_json"])
            d["practice_activities"] = json.loads(d["practice_json"])
            result.append(d)
        return result


def get_user_lesson_progress(user_id: int, db_path: Path | None = None) -> dict[int, dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT lesson_id, completed, practice_score, completed_at FROM lesson_progress WHERE user_id = ?",
            (user_id,),
        ).fetchall()
        return {int(r["lesson_id"]): dict(r) for r in rows}


def mark_lesson_completed(
    user_id: int,
    lesson_id: int,
    practice_score: float,
    xp_reward: int,
    lesson_title: str,
    db_path: Path | None = None,
) -> tuple[bool, list[dict[str, Any]]]:
    """Mark a lesson complete; awards XP only on first completion."""
    now = utc_now_str()
    first_time = False
    with get_connection(db_path) as conn:
        existing = conn.execute(
            "SELECT id, completed FROM lesson_progress WHERE user_id = ? AND lesson_id = ?",
            (user_id, lesson_id),
        ).fetchone()
        if existing:
            if existing["completed"] == 0:
                first_time = True
            conn.execute(
                "UPDATE lesson_progress SET completed = 1, practice_score = ?, completed_at = ? WHERE id = ?",
                (practice_score, now, existing["id"]),
            )
        else:
            first_time = True
            conn.execute(
                "INSERT INTO lesson_progress (user_id, lesson_id, completed, practice_score, completed_at) VALUES (?, ?, 1, ?, ?)",
                (user_id, lesson_id, practice_score, now),
            )

    badges = award_xp_and_update_streak(
        user_id=user_id,
        source="lesson",
        points=xp_reward if first_time else 0,
        description=f"Completed lesson: {lesson_title}",
        db_path=db_path,
    )
    return first_time, badges


def add_lesson(
    level: str,
    module_order: int,
    title: str,
    objectives: list[str],
    explanation: str,
    tamil_explanation: str,
    examples: list[dict[str, str]],
    practice_activities: list[dict[str, Any]],
    xp_reward: int,
    created_by: int,
    db_path: Path | None = None,
) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO lessons (level, module_order, title, objectives_json, explanation, tamil_explanation, examples_json, practice_json, xp_reward, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                level,
                module_order,
                title,
                json.dumps(objectives, ensure_ascii=False),
                explanation,
                tamil_explanation,
                json.dumps(examples, ensure_ascii=False),
                json.dumps(practice_activities, ensure_ascii=False),
                xp_reward,
                created_by,
                utc_now_str(),
            ),
        )
        return int(cur.lastrowid)


def delete_lesson(lesson_id: int, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))


# ==================== LISTENING ====================

def get_listening_lessons(level: str | None = None, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        if level and level != "All":
            rows = conn.execute("SELECT * FROM listening_lessons WHERE level = ? ORDER BY id ASC", (level,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM listening_lessons ORDER BY id ASC").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["questions"] = json.loads(d["questions_json"])
            out.append(d)
        return out


def add_listening_lesson(
    level: str,
    category: str,
    title: str,
    transcript: str,
    tamil_summary: str,
    audio_path: str,
    questions: list[dict[str, Any]],
    xp_reward: int = 40,
    db_path: Path | None = None,
) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO listening_lessons (level, category, title, transcript, tamil_summary, audio_path, questions_json, xp_reward, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (level, category, title, transcript, tamil_summary, audio_path, json.dumps(questions, ensure_ascii=False), xp_reward, utc_now_str()),
        )
        return int(cur.lastrowid)


def update_listening_audio_path(listening_id: int, audio_path: str, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("UPDATE listening_lessons SET audio_path = ? WHERE id = ?", (audio_path, listening_id))


def save_listening_attempt(
    user_id: int,
    listening_id: int,
    title: str,
    obtained_marks: float,
    total_marks: float,
    xp_reward: int,
    db_path: Path | None = None,
) -> tuple[float, list[dict[str, Any]]]:
    pct = calculate_percentage(obtained_marks, total_marks)
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO listening_progress (user_id, listening_id, obtained_marks, total_marks, percentage, completed_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, listening_id, obtained_marks, total_marks, pct, utc_now_str()),
        )
    earned_xp = max(10, int(round(xp_reward * (pct / 100.0))))
    badges = award_xp_and_update_streak(user_id, "listening", earned_xp, f"Listening test: {title} ({pct}%)", db_path=db_path)
    return pct, badges


def get_listening_history(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT lp.*, ll.title, ll.level, ll.category
            FROM listening_progress lp
            JOIN listening_lessons ll ON ll.id = lp.listening_id
            WHERE lp.user_id = ?
            ORDER BY lp.completed_at DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


# ==================== QUESTIONS & EXAMINATIONS ====================

def get_questions(category: str | None = None, level: str | None = None, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        query = "SELECT * FROM questions WHERE 1=1"
        params: list[Any] = []
        if category and category != "All":
            query += " AND category = ?"
            params.append(category)
        if level and level != "All":
            query += " AND level = ?"
            params.append(level)
        query += " ORDER BY id ASC"
        rows = conn.execute(query, params).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["options"] = json.loads(d["options_json"])
            out.append(d)
        return out


def add_question(
    category: str,
    level: str,
    question_type: str,
    question_text: str,
    options: list[str],
    correct_answer: str,
    explanation: str,
    marks: int = 1,
    passage: str = "",
    is_ai_generated: int = 0,
    db_path: Path | None = None,
) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO questions (category, level, question_type, question_text, passage, options_json, correct_answer, explanation, marks, is_ai_generated, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                category,
                level,
                question_type,
                question_text,
                passage,
                json.dumps(options, ensure_ascii=False),
                correct_answer,
                explanation,
                int(marks),
                int(is_ai_generated),
                utc_now_str(),
            ),
        )
        return int(cur.lastrowid)


def delete_question(question_id: int, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM questions WHERE id = ?", (question_id,))


def save_test_result(
    user_id: int,
    test_category: str,
    level: str,
    total_marks: float,
    obtained_marks: float,
    time_taken_seconds: int,
    details: list[dict[str, Any]],
    db_path: Path | None = None,
) -> tuple[float, list[dict[str, Any]]]:
    pct = calculate_percentage(obtained_marks, total_marks)
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO test_results (user_id, test_category, level, total_marks, obtained_marks, percentage, time_taken_seconds, details_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, test_category, level, total_marks, obtained_marks, pct, int(time_taken_seconds), json.dumps(details, ensure_ascii=False), utc_now_str()),
        )
    xp = max(15, int(round(obtained_marks * 15)))
    badges = award_xp_and_update_streak(user_id, "test", xp, f"{test_category} ({level}) - {pct}%", db_path=db_path)
    return pct, badges


def get_test_results(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM test_results WHERE user_id = ? ORDER BY created_at DESC, id DESC",
            (user_id,),
        ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["details"] = json.loads(d["details_json"])
            out.append(d)
        return out


# ==================== SPEAKING & SCHEDULER ====================

def save_speaking_session(
    user_id: int,
    session_type: str,
    topic: str,
    transcript: str = "",
    duration_minutes: float = 0.0,
    fluency_score: float | None = None,
    grammar_score: float | None = None,
    vocabulary_score: float | None = None,
    pronunciation_score: float | None = None,
    sentence_score: float | None = None,
    feedback: str = "",
    slot_period: str = "",
    scheduled_date: str = "",
    scheduled_time: str = "",
    status: str = "completed",
    db_path: Path | None = None,
) -> tuple[int, list[dict[str, Any]]]:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO speaking_sessions (
                user_id, session_type, topic, transcript, duration_minutes,
                fluency_score, grammar_score, vocabulary_score, pronunciation_score, sentence_score,
                feedback, slot_period, scheduled_date, scheduled_time, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                session_type,
                topic,
                transcript,
                round(float(duration_minutes), 2),
                fluency_score,
                grammar_score,
                vocabulary_score,
                pronunciation_score,
                sentence_score,
                feedback,
                slot_period,
                scheduled_date,
                scheduled_time,
                status,
                utc_now_str(),
            ),
        )
        sid = int(cur.lastrowid)

    badges: list[dict[str, Any]] = []
    if status == "completed":
        source = "roleplay" if session_type == "roleplay" else "speaking"
        xp = max(20, int(round(max(1.0, duration_minutes) * 10)))
        badges = award_xp_and_update_streak(user_id, source, xp, f"Speaking practice ({session_type}): {topic}", db_path=db_path)
    return sid, badges


def update_scheduled_session_status(
    session_id: int,
    status: str,
    duration_minutes: float = 0.0,
    feedback: str = "",
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT user_id, topic FROM speaking_sessions WHERE id = ?", (session_id,)).fetchone()
        if not row:
            return []
        conn.execute(
            "UPDATE speaking_sessions SET status = ?, duration_minutes = ?, feedback = ? WHERE id = ?",
            (status, round(float(duration_minutes), 2), feedback, session_id),
        )
        user_id = int(row["user_id"])
        topic = row["topic"]

    if status == "completed":
        xp = max(25, int(round(max(1.0, duration_minutes) * 12)))
        return award_xp_and_update_streak(user_id, "speaking", xp, f"Completed scheduled speaking: {topic}", db_path=db_path)
    return []


def get_speaking_sessions(user_id: int, session_type: str | None = None, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        if session_type:
            rows = conn.execute(
                "SELECT * FROM speaking_sessions WHERE user_id = ? AND session_type = ? ORDER BY id DESC",
                (user_id, session_type),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM speaking_sessions WHERE user_id = ? ORDER BY id DESC",
                (user_id,),
            ).fetchall()
        return [dict(r) for r in rows]


# ==================== VIDEO LESSONS ====================

def get_video_lessons(category: str | None = None, level: str | None = None, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        q = "SELECT * FROM video_lessons WHERE 1=1"
        params: list[Any] = []
        if category and category != "All":
            q += " AND category = ?"
            params.append(category)
        if level and level != "All":
            q += " AND level = ?"
            params.append(level)
        q += " ORDER BY id ASC"
        rows = conn.execute(q, params).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["questions"] = json.loads(d["questions_json"])
            out.append(d)
        return out


def add_video_lesson(
    level: str,
    category: str,
    title: str,
    description: str,
    video_source: str,
    transcript: str,
    questions: list[dict[str, Any]],
    db_path: Path | None = None,
) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO video_lessons (level, category, title, description, video_source, transcript, questions_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (level, category, title, description, video_source, transcript, json.dumps(questions, ensure_ascii=False), utc_now_str()),
        )
        return int(cur.lastrowid)


def delete_video_lesson(video_id: int, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM video_lessons WHERE id = ?", (video_id,))


# ==================== NOTES, GOALS, CHALLENGES, FEEDBACK, CERTIFICATES ====================

def get_notes(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM notes WHERE user_id = ? ORDER BY updated_at DESC", (user_id,)).fetchall()]


def save_note(user_id: int, title: str, category: str, content: str, db_path: Path | None = None) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO notes (user_id, title, category, content, updated_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, title, category, content, utc_now_str()),
        )
        return int(cur.lastrowid)


def delete_note(note_id: int, user_id: int, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM notes WHERE id = ? AND user_id = ?", (note_id, user_id))


def get_learning_goals(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        _sync_goal_progress(conn, user_id)
        return [dict(r) for r in conn.execute("SELECT * FROM learning_goals WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()]


def add_learning_goal(user_id: int, goal_title: str, target_type: str, target_value: int, due_date: str, db_path: Path | None = None) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO learning_goals (user_id, goal_title, target_type, target_value, current_value, due_date, status, created_at)
            VALUES (?, ?, ?, ?, 0, ?, 'active', ?)
            """,
            (user_id, goal_title, target_type, int(target_value), due_date, utc_now_str()),
        )
        _sync_goal_progress(conn, user_id)
        return int(cur.lastrowid)


def delete_learning_goal(goal_id: int, user_id: int, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM learning_goals WHERE id = ? AND user_id = ?", (goal_id, user_id))


def get_daily_challenge_attempt(user_id: int, challenge_date: str, db_path: Path | None = None) -> dict[str, Any] | None:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM daily_challenge_attempts WHERE user_id = ? AND challenge_date = ?",
            (user_id, challenge_date),
        ).fetchone()
        return dict(row) if row else None


def save_daily_challenge_attempt(user_id: int, challenge_date: str, is_correct: bool, db_path: Path | None = None) -> tuple[int, list[dict[str, Any]]]:
    xp = 30 if is_correct else 10
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO daily_challenge_attempts (user_id, challenge_date, is_correct, xp_awarded, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, challenge_date, 1 if is_correct else 0, xp, utc_now_str()),
        )
    badges = award_xp_and_update_streak(user_id, "daily_challenge", xp, f"Daily English Challenge ({challenge_date})", db_path=db_path)
    return xp, badges


def submit_student_feedback(user_id: int, rating: int, category: str, message: str, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            "INSERT INTO student_feedback (user_id, rating, category, message, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, int(rating), category, message, utc_now_str()),
        )


def get_student_feedback(user_id: int | None = None, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        if user_id is not None:
            rows = conn.execute(
                "SELECT * FROM student_feedback WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT sf.*, u.full_name, u.username
                FROM student_feedback sf
                JOIN users u ON u.id = sf.user_id
                ORDER BY sf.created_at DESC
                """
            ).fetchall()
        return [dict(r) for r in rows]


def get_leaderboard(limit: int = 20, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT u.id, u.full_name, u.username,
                   COALESCE(sp.current_level, 'Beginner') AS current_level,
                   COALESCE(sp.streak_days, 0) AS streak_days,
                   COALESCE((SELECT SUM(xp.points) FROM xp_points xp WHERE xp.user_id = u.id), 0) AS total_xp,
                   COALESCE((SELECT COUNT(*) FROM lesson_progress lp WHERE lp.user_id = u.id AND lp.completed = 1), 0) AS lessons_done,
                   COALESCE((SELECT ROUND(AVG(tr.percentage), 1) FROM test_results tr WHERE tr.user_id = u.id), 0) AS avg_score
            FROM users u
            LEFT JOIN student_profiles sp ON sp.user_id = u.id
            WHERE u.role = 'student' AND u.is_active = 1
            ORDER BY total_xp DESC, avg_score DESC, lessons_done DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_or_issue_certificate(user_id: int, level: str, db_path: Path | None = None) -> dict[str, Any] | None:
    """Check real level completion criteria (all lessons in level + >=60% on a Final/Weekly test or >=70% overall) and issue certificate."""
    with get_connection(db_path) as conn:
        existing = conn.execute(
            "SELECT * FROM certificates WHERE user_id = ? AND level = ?",
            (user_id, level),
        ).fetchone()
        if existing:
            return dict(existing)

        total_lvl = conn.execute("SELECT COUNT(*) FROM lessons WHERE level = ?", (level,)).fetchone()[0]
        done_lvl = conn.execute(
            """
            SELECT COUNT(*) FROM lesson_progress lp
            JOIN lessons l ON l.id = lp.lesson_id
            WHERE lp.user_id = ? AND lp.completed = 1 AND l.level = ?
            """,
            (user_id, level),
        ).fetchone()[0]
        best_final = conn.execute(
            """
            SELECT COALESCE(MAX(percentage), 0) FROM test_results
            WHERE user_id = ? AND (test_category = 'Final Level Examination' OR level = ?)
            """,
            (user_id, level),
        ).fetchone()[0]

        if total_lvl > 0 and done_lvl >= total_lvl and best_final >= 60.0:
            code = f"SP-{level[:3].upper()}-{user_id:04d}-{secrets.token_hex(3).upper()}"
            now = utc_now_str()
            conn.execute(
                "INSERT INTO certificates (user_id, level, certificate_code, issued_at) VALUES (?, ?, ?, ?)",
                (user_id, level, code, now),
            )
            return {"user_id": user_id, "level": level, "certificate_code": code, "issued_at": now}
        return None


def get_user_certificates(user_id: int, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM certificates WHERE user_id = ? ORDER BY issued_at DESC", (user_id,)).fetchall()]


# ==================== ADMIN QUERIES ====================

def get_all_students_overview(db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT u.id, u.username, u.full_name, u.email, u.role, u.is_active, u.created_at, u.last_login,
                   COALESCE(sp.current_level, 'Beginner') AS current_level,
                   COALESCE(sp.streak_days, 0) AS streak_days,
                   COALESCE((SELECT SUM(xp.points) FROM xp_points xp WHERE xp.user_id = u.id), 0) AS total_xp,
                   COALESCE((SELECT COUNT(*) FROM lesson_progress lp WHERE lp.user_id = u.id AND lp.completed = 1), 0) AS completed_lessons,
                   COALESCE((SELECT COUNT(*) FROM test_results tr WHERE tr.user_id = u.id), 0) AS tests_taken,
                   COALESCE((SELECT ROUND(AVG(tr.percentage), 2) FROM test_results tr WHERE tr.user_id = u.id), 0) AS avg_percentage,
                   COALESCE((SELECT ROUND(SUM(ss.duration_minutes), 1) FROM speaking_sessions ss WHERE ss.user_id = u.id AND ss.status = 'completed'), 0) AS speaking_minutes
            FROM users u
            LEFT JOIN student_profiles sp ON sp.user_id = u.id
            ORDER BY u.id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def toggle_user_active(user_id: int, is_active: int, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("UPDATE users SET is_active = ? WHERE id = ?", (int(is_active), user_id))
