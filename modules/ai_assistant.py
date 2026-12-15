"""Module 7: AI Personal English Assistant powered by Google Gemini API."""

from __future__ import annotations

import streamlit as st

from database import get_student_dashboard_data, get_test_results
from utils.ai_service import ask_english_tutor, is_ai_configured
from utils.speech_service import synthesize_speech

ASSISTANT_MODES = [
    "Ask English Question",
    "Grammar Correction",
    "Sentence Improvement",
    "Tamil to English Translation",
    "English to Tamil Meaning",
    "Vocabulary & Example Sentences",
    "Writing Assistance",
    "Professional Email Assistance",
    "Personalized Learning Suggestions",
]


def render_ai_assistant(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    level = profile.get("current_level", "Beginner")

    st.title("AI Personal English Tutor")
    st.caption("Powered by Google Gemini API — get instant grammar corrections, Tamil explanations, translations, email drafts, and personalized guidance.")

    if not is_ai_configured():
        st.warning(
            "Google Gemini API key is not configured yet. Add `GEMINI_API_KEY` to your `.env` file and restart SpeakPro AI to chat with your AI tutor."
        )

    c1, c2, c3 = st.columns([2, 1, 1])
    mode = c1.selectbox("Assistant Mode", ASSISTANT_MODES)
    include_tamil = c2.toggle("Include Tamil Explanation (தமிழ்)", value=bool(profile.get("tamil_support", 1)))
    if c3.button("Clear Chat", use_container_width=True):
        st.session_state["ai_tutor_messages"] = []
        st.rerun()

    if "ai_tutor_messages" not in st.session_state:
        st.session_state["ai_tutor_messages"] = []

    # Build real student context for personalized advice
    dash = get_student_dashboard_data(user_id)
    tests = get_test_results(user_id)
    weak_cats = [t["test_category"] for t in tests if t["percentage"] < 70]
    student_ctx = (
        f"Level={level}, CompletedLessons={dash['completed_lessons']}/{dash['total_lessons']}, "
        f"AvgTest={dash['avg_test_percentage']}%, SpeakingMinutes={dash['speaking_minutes']}, "
        f"WeakCategories={list(dict.fromkeys(weak_cats))}"
    )

    # Quick starter button for Personalized Learning Suggestions
    if mode == "Personalized Learning Suggestions":
        if st.button("Generate My Personalized Study Advice Now", type="primary"):
            prompt_text = "Based on my current learning stats and weak areas, suggest what I should study and practice next."
            st.session_state["ai_tutor_messages"].append({"role": "user", "content": f"[{mode}] {prompt_text}"})
            with st.spinner("Analyzing your learning progress with Gemini AI..."):
                ok, reply = ask_english_tutor(
                    prompt_text,
                    mode=mode,
                    student_level=level,
                    include_tamil=include_tamil,
                    chat_history=st.session_state["ai_tutor_messages"],
                    student_context=student_ctx,
                )
            if ok:
                st.session_state["ai_tutor_messages"].append({"role": "assistant", "content": reply})
                st.rerun()
            else:
                st.error(reply)

    # Display chat history
    for idx, msg in enumerate(st.session_state["ai_tutor_messages"]):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg["role"] == "assistant" and idx == len(st.session_state["ai_tutor_messages"]) - 1:
                if st.button("Listen to Reply", key=f"tts_tutor_{idx}"):
                    ok_a, audio_bytes, mime, info = synthesize_speech(msg["content"][:800], prefix=f"tutor_{idx}")
                    if ok_a and audio_bytes:
                        st.audio(audio_bytes, format=mime)
                    else:
                        st.warning(info)

    placeholders = {
        "Ask English Question": "Ask any English grammar, usage, or speaking question...",
        "Grammar Correction": "Paste a sentence to check and correct its grammar...",
        "Sentence Improvement": "Paste a sentence to make it more natural or professional...",
        "Tamil to English Translation": "Type a Tamil sentence (or Tanglish) to translate into natural English...",
        "English to Tamil Meaning": "Enter an English word or sentence for its Tamil meaning and examples...",
        "Vocabulary & Example Sentences": "Enter a word to learn meanings, synonyms, and example sentences...",
        "Writing Assistance": "Share your paragraph, essay topic, or draft for writing help...",
        "Professional Email Assistance": "Describe who you are emailing and the purpose (e.g., leave request, follow-up)...",
        "Personalized Learning Suggestions": "Ask about your next study focus or weak areas...",
    }

    user_prompt = st.chat_input(placeholders.get(mode, "Type your English question..."))
    if user_prompt:
        st.session_state["ai_tutor_messages"].append({"role": "user", "content": f"[{mode}] {user_prompt}"})
        with st.chat_message("user"):
            st.write(f"[{mode}] {user_prompt}")

        with st.chat_message("assistant"):
            with st.spinner("SpeakPro AI is thinking..."):
                ok, reply = ask_english_tutor(
                    user_prompt,
                    mode=mode,
                    student_level=level,
                    include_tamil=include_tamil,
                    chat_history=st.session_state["ai_tutor_messages"][:-1],
                    student_context=student_ctx,
                )
            if ok:
                st.write(reply)
                st.session_state["ai_tutor_messages"].append({"role": "assistant", "content": reply})
                st.rerun()
            else:
                st.error(reply)
