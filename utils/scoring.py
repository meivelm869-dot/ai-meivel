"""Scoring, percentage calculation, and answer normalization utilities."""

from __future__ import annotations

import re
from typing import Any


def calculate_percentage(obtained_marks: float, total_marks: float) -> float:
    """Calculate percentage strictly using: Percentage = (Obtained Marks / Total Marks) * 100."""
    if total_marks <= 0:
        return 0.0
    pct = (float(obtained_marks) / float(total_marks)) * 100.0
    return round(max(0.0, min(100.0, pct)), 2)


def normalize_answer(text: str) -> str:
    """Normalize text answers for fair automated checking of fill-in-the-blank and corrections."""
    cleaned = str(text or "").strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned.rstrip(".!?")
    return cleaned


def evaluate_question_answer(question: dict[str, Any], user_answer: str) -> tuple[bool, float]:
    """Evaluate a single question response and return (is_correct, marks_awarded)."""
    marks = float(question.get("marks", 1) or 1)
    q_type = question.get("question_type", "mcq")
    expected = str(question.get("correct_answer", ""))
    given = str(user_answer or "")

    if not given.strip():
        return False, 0.0

    if q_type == "mcq":
        is_correct = given.strip().lower() == expected.strip().lower()
    else:
        is_correct = normalize_answer(given) == normalize_answer(expected)

    return is_correct, (marks if is_correct else 0.0)


def grade_question_set(questions: list[dict[str, Any]], user_answers: dict[int, str]) -> dict[str, Any]:
    """Grade an entire exam/quiz and compute obtained marks, total marks, and percentage."""
    total_marks = 0.0
    obtained_marks = 0.0
    details: list[dict[str, Any]] = []

    for idx, q in enumerate(questions):
        q_marks = float(q.get("marks", 1) or 1)
        total_marks += q_marks
        user_ans = user_answers.get(idx, "")
        is_correct, awarded = evaluate_question_answer(q, user_ans)
        obtained_marks += awarded
        details.append(
            {
                "index": idx + 1,
                "question_type": q.get("question_type", "mcq"),
                "question_text": q.get("question_text", ""),
                "user_answer": user_ans if str(user_ans).strip() else "(No answer)",
                "correct_answer": q.get("correct_answer", ""),
                "explanation": q.get("explanation", ""),
                "is_correct": is_correct,
                "marks_awarded": awarded,
                "max_marks": q_marks,
            }
        )

    percentage = calculate_percentage(obtained_marks, total_marks)
    return {
        "total_marks": round(total_marks, 2),
        "obtained_marks": round(obtained_marks, 2),
        "percentage": percentage,
        "details": details,
    }


def compute_level_from_xp(total_xp: int) -> tuple[str, int, str | None]:
    """Return (current_xp_tier, next_tier_xp, next_tier_name) from total XP."""
    if total_xp >= 1500:
        return "Expert", 1500, None
    if total_xp >= 800:
        return "Advanced", 1500, "Expert"
    if total_xp >= 300:
        return "Intermediate", 800, "Advanced"
    return "Beginner", 300, "Intermediate"


def get_grade_label(percentage: float) -> str:
    """Map percentage to a clear educational grade band."""
    if percentage >= 90:
        return "Outstanding (A+)"
    if percentage >= 80:
        return "Excellent (A)"
    if percentage >= 70:
        return "Very Good (B)"
    if percentage >= 60:
        return "Good (C)"
    if percentage >= 50:
        return "Pass (D)"
    return "Needs Practice (E)"
