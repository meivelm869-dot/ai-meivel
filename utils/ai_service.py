"""Google Gemini API integration for SpeakPro AI (no fake AI fallbacks)."""

from __future__ import annotations

import json
import os
import re
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import BASE_DIR, GEMINI_FALLBACK_MODELS, GEMINI_MODEL


def _get_api_key() -> str:
    load_dotenv(BASE_DIR / ".env", override=True)
    return os.getenv("GEMINI_API_KEY", "").strip()


def _get_model_candidates() -> list[str]:
    load_dotenv(BASE_DIR / ".env", override=True)
    primary = os.getenv("GEMINI_MODEL", GEMINI_MODEL).strip() or GEMINI_MODEL
    ordered = [primary] + list(GEMINI_FALLBACK_MODELS)
    return list(dict.fromkeys(m for m in ordered if m))


def is_ai_configured() -> bool:
    key = _get_api_key()
    return bool(key) and key != "your_google_gemini_api_key_here"


def _get_client() -> tuple[genai.Client | None, str | None]:
    key = _get_api_key()
    if not key or key == "your_google_gemini_api_key_here":
        return None, (
            "Google Gemini API key is not configured. Set GEMINI_API_KEY in your .env file "
            "(see .env.example and README.md) and restart the app."
        )
    try:
        client = genai.Client(
            api_key=key,
            http_options=types.HttpOptions(timeout=30000),
        )
        return client, None
    except Exception as exc:
        return None, f"Failed to initialize Gemini client: {exc}"


def _extract_json(text: str) -> Any:
    """Extract clean JSON object or array from model output."""
    cleaned = (text or "").strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        cleaned = fence.group(1).strip()
    return json.loads(cleaned)


def _generate_text(
    prompt: str,
    system_instruction: str,
    temperature: float = 0.5,
    response_mime_type: str | None = None,
) -> tuple[bool, str]:
    client, err = _get_client()
    if err or client is None:
        return False, err or "Gemini client unavailable."

    config_kwargs: dict[str, Any] = {
        "system_instruction": system_instruction,
        "temperature": temperature,
    }
    if response_mime_type:
        config_kwargs["response_mime_type"] = response_mime_type
    gen_config = types.GenerateContentConfig(**config_kwargs)

    last_error = "No compatible Gemini models responded."
    for model_name in _get_model_candidates():
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=gen_config,
            )
            text = (response.text or "").strip()
            if text:
                return True, text
            last_error = f"Model {model_name} returned an empty response."
        except Exception as exc:
            err_msg = str(exc)
            last_error = f"{model_name}: {err_msg}"
            # Fall back to next 2026 model on model deprecation, rate/quota, or transient overload
            if any(code in err_msg for code in ("404", "429", "503", "504", "NOT_FOUND", "UNAVAILABLE", "DEADLINE_EXCEEDED", "RESOURCE_EXHAUSTED")):
                continue
            return False, f"Gemini API error ({model_name}): {err_msg}"

    return False, f"Gemini API error across available 2026 models: {last_error}"


def ask_english_tutor(
    user_input: str,
    mode: str,
    student_level: str,
    include_tamil: bool,
    chat_history: list[dict[str, str]] | None = None,
    student_context: str = "",
) -> tuple[bool, str]:
    """Run the AI Personal English Assistant across tutoring, translation, grammar, and writing modes."""
    tamil_rule = (
        "Explain any mistakes clearly in simple English first, AND include a helpful Tamil explanation (தமிழ் விளக்கம்) right below."
        if include_tamil
        else "Explain clearly in simple, encouraging English."
    )
    system_instruction = (
        f"You are SpeakPro AI, a warm, expert English Communication Tutor for a {student_level}-level learner. "
        f"{tamil_rule} "
        "Keep answers practical, structured with bullet points when useful, and encourage the learner."
    )

    history_block = ""
    if chat_history:
        recent = chat_history[-8:]
        history_block = "Recent conversation:\n" + "\n".join(
            f"{m['role'].capitalize()}: {m['content']}" for m in recent
        ) + "\n\n"

    prompt = (
        f"Task Mode: {mode}\n"
        f"Student Context: {student_context or 'None'}\n\n"
        f"{history_block}"
        f"Student Request:\n{user_input}"
    )
    return _generate_text(prompt, system_instruction, temperature=0.5)


def generate_verified_questions(
    category: str,
    level: str,
    count: int = 5,
    topic_hint: str = "",
) -> tuple[bool, list[dict[str, Any]], str]:
    """Generate structured exam questions via Gemini and strictly validate verified answers."""
    system_instruction = (
        "You are an English assessment author. Output ONLY valid JSON (no markdown commentary outside JSON). "
        "Every question MUST have a single unambiguous, factually verified correct_answer."
    )
    prompt = f"""
Create {count} high-quality English examination questions as a JSON array.
Category: {category}
Student Level: {level}
Topic focus: {topic_hint or category}

Each item in the JSON array MUST follow this exact schema:
{{
  "question_type": "mcq" | "fill_blank" | "sentence_correction",
  "question_text": "clear question prompt",
  "passage": "reading or listening transcript passage if category is Reading Test or Listening Test, otherwise empty string",
  "options": ["opt1", "opt2", "opt3", "opt4"] (required 4 distinct choices for mcq; empty list [] for fill_blank or sentence_correction),
  "correct_answer": "exact string matching one of options if mcq, or exact expected answer for fill_blank/sentence_correction",
  "explanation": "concise grammar/vocabulary reason why the answer is correct",
  "marks": 1 or 2
}}

Rules:
- Include a mix of mcq, fill_blank, and sentence_correction where appropriate (for Listening Test or Reading Test, include a short passage and mcq/fill_blank).
- For mcq, correct_answer MUST appear verbatim inside options.
- Never leave correct_answer or explanation empty.
"""
    ok, raw = _generate_text(prompt, system_instruction, temperature=0.3, response_mime_type="application/json")
    if not ok:
        return False, [], raw

    try:
        parsed = _extract_json(raw)
        if not isinstance(parsed, list):
            return False, [], "AI output was not a JSON list of questions."
    except Exception as exc:
        return False, [], f"Could not parse AI question set JSON: {exc}"

    verified: list[dict[str, Any]] = []
    for item in parsed:
        if not isinstance(item, dict):
            continue
        q_type = str(item.get("question_type", "mcq")).strip()
        if q_type not in {"mcq", "fill_blank", "sentence_correction"}:
            q_type = "mcq"
        q_text = str(item.get("question_text", "")).strip()
        correct = str(item.get("correct_answer", "")).strip()
        explanation = str(item.get("explanation", "")).strip()
        options = [str(o).strip() for o in (item.get("options") or []) if str(o).strip()]
        passage = str(item.get("passage", "")).strip()
        marks = int(item.get("marks", 1) or 1)
        marks = max(1, min(5, marks))

        if not q_text or not correct or not explanation:
            continue
        if q_type == "mcq":
            if len(options) < 2:
                continue
            if correct not in options:
                # Try case-insensitive match before rejecting
                matched = [o for o in options if o.lower() == correct.lower()]
                if matched:
                    correct = matched[0]
                else:
                    continue

        verified.append(
            {
                "category": category,
                "level": level,
                "question_type": q_type,
                "question_text": q_text,
                "passage": passage,
                "options": options if q_type == "mcq" else [],
                "correct_answer": correct,
                "explanation": explanation,
                "marks": marks,
            }
        )

    if not verified:
        return False, [], "AI returned questions that failed answer verification. Please try again."
    return True, verified, f"Generated and verified {len(verified)} questions."


def evaluate_speaking_transcript(
    topic: str,
    transcript: str,
    student_level: str,
    target_text: str = "",
    include_tamil: bool = True,
) -> tuple[bool, dict[str, Any] | None, str]:
    """Evaluate a student's spoken transcript on Fluency, Grammar, Vocabulary, Pronunciation cues, and Sentence Formation."""
    system_instruction = (
        "You are an honest, supportive English Speaking Coach. "
        "Note that the input transcript came from automated Speech-to-Text, which can occasionally mishear words; "
        "never pretend voice recognition is infallible. Output ONLY valid JSON."
    )
    tamil_clause = 'Include a "tamil_tip" field with helpful guidance in Tamil.' if include_tamil else 'Set "tamil_tip" to "".'
    target_clause = f"Expected Read-Aloud Text:\n{target_text}\n" if target_text else ""

    prompt = f"""
Evaluate this {student_level}-level student's spoken English transcript.
Topic: {topic}
{target_clause}
Recognized Speech Transcript:
\"\"\"{transcript}\"\"\"

Return ONLY a JSON object with this exact schema:
{{
  "fluency_score": <number 0-10>,
  "grammar_score": <number 0-10>,
  "vocabulary_score": <number 0-10>,
  "pronunciation_score": <number 0-10>,
  "sentence_formation_score": <number 0-10>,
  "strengths": ["point 1", "point 2"],
  "corrections": ["correction 1", "correction 2"],
  "improved_response": "a natural, slightly upgraded version of what the student tried to say",
  "suggestions": "practical next-step tip (mentioning politely if STT may have misheard anything)",
  "tamil_tip": "Tamil explanation if requested"
}}
{tamil_clause}
"""
    ok, raw = _generate_text(prompt, system_instruction, temperature=0.3, response_mime_type="application/json")
    if not ok:
        return False, None, raw
    try:
        data = _extract_json(raw)
        if not isinstance(data, dict):
            return False, None, "AI evaluation response was not a JSON object."
        for key in ("fluency_score", "grammar_score", "vocabulary_score", "pronunciation_score", "sentence_formation_score"):
            val = float(data.get(key, 5.0))
            data[key] = round(max(0.0, min(10.0, val)), 1)
        return True, data, "Evaluation complete."
    except Exception as exc:
        return False, None, f"Could not parse AI speaking feedback JSON: {exc}"


def roleplay_reply(
    scenario_title: str,
    partner_role: str,
    student_level: str,
    history: list[dict[str, str]],
    user_message: str,
) -> tuple[bool, str]:
    """Generate the next natural conversational turn in an AI Roleplay scenario."""
    system_instruction = (
        f"You are playing the role of '{partner_role}' in an English communication roleplay: '{scenario_title}'. "
        f"Your conversation partner is an English learner at the {student_level} level. "
        "Stay completely in character, keep replies realistic, natural, and concise (2–4 sentences), "
        "and end with a natural follow-up question or cue to keep the dialogue flowing. "
        "Save detailed grammar corrections for the end-of-session review."
    )
    convo = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in history[-10:])
    prompt = f"Dialogue so far:\n{convo}\n\nSTUDENT: {user_message}\n\nRespond in character as {partner_role}:"
    return _generate_text(prompt, system_instruction, temperature=0.7)


def roleplay_feedback(
    scenario_title: str,
    student_level: str,
    history: list[dict[str, str]],
    include_tamil: bool = True,
) -> tuple[bool, str]:
    """Provide structured post-session corrections and coaching after an AI Roleplay."""
    tamil_rule = "Include a concise Tamil summary of key corrections." if include_tamil else ""
    system_instruction = (
        f"You are an English communication coach reviewing a {student_level}-level student's '{scenario_title}' roleplay transcript. "
        "Give encouraging, concrete feedback with sections: 1) What Went Well, 2) Grammar & Phrasing Corrections (Original -> Better), "
        "3) Useful Vocabulary for This Scenario, and 4) Overall Rating out of 10. " + tamil_rule
    )
    convo = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in history)
    return _generate_text(f"Roleplay Transcript:\n{convo}", system_instruction, temperature=0.4)


def generate_video_dialogue_script(video_title: str, level: str, transcript: str) -> tuple[bool, str]:
    """Create a printable 2-person practice dialogue script and roleplay prompt based on a video lesson."""
    system_instruction = "You are an EdTech curriculum designer creating practical English speaking dialogues."
    prompt = (
        f"Based on the video lesson '{video_title}' ({level} level) and its summary:\n{transcript}\n\n"
        "Create:\n"
        "1. A realistic 8-line two-person practice dialogue script (Speaker A & Speaker B) using key phrases from the lesson.\n"
        "2. Three key expressions with Tamil meanings.\n"
        "3. A short roleplay prompt the student can practice right now."
    )
    return _generate_text(prompt, system_instruction, temperature=0.6)


def generate_personalized_study_plan(
    stats: dict[str, Any],
    weak_areas: list[str],
    include_tamil: bool = True,
) -> tuple[bool, str]:
    """Generate a personalized learning plan using the student's actual SQLite statistics."""
    tamil_note = "Also add 2–3 encouraging summary lines in Tamil." if include_tamil else ""
    system_instruction = "You are an English academic advisor. Base your advice strictly on the student's real metrics."
    prompt = (
        f"Student Level: {stats['profile'].get('current_level', 'Beginner')}\n"
        f"Completed Lessons: {stats['completed_lessons']} / {stats['total_lessons']}\n"
        f"Tests Taken: {stats['test_count']}, Average Score: {stats['avg_test_percentage']}%, Highest: {stats['highest_test_percentage']}%\n"
        f"Speaking Practice Minutes: {stats['speaking_minutes']}\n"
        f"Listening Progress: {stats['listening_progress_pct']}%\n"
        f"Current Streak: {stats['profile'].get('streak_days', 0)} days\n"
        f"Identified Weak Areas: {', '.join(weak_areas) if weak_areas else 'None yet (keep building consistency)'}\n\n"
        f"Create a concise 7-day personalized English improvement plan tailored to these exact metrics. {tamil_note}"
    )
    return _generate_text(prompt, system_instruction, temperature=0.5)


def lookup_dictionary_word(word: str, include_tamil: bool = True) -> tuple[bool, str]:
    """Explain an English word with definition, pronunciation guide, synonyms, examples, and Tamil meaning."""
    tamil_req = "- Tamil Meaning (தமிழ் அர்த்தம்)\n" if include_tamil else ""
    system_instruction = "You are a clear, learner-friendly English-Tamil dictionary assistant."
    prompt = (
        f"Explain the English word or phrase: '{word}'\n"
        "Include:\n"
        "- Part of speech & simple pronunciation guide\n"
        "- Clear English definition\n"
        f"{tamil_req}"
        "- 3 common synonyms & collocations\n"
        "- 2 natural example sentences"
    )
    return _generate_text(prompt, system_instruction, temperature=0.3)
