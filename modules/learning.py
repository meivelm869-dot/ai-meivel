"""Module 3: Structured English Learning across Beginner, Intermediate, and Advanced levels."""

from __future__ import annotations

import streamlit as st

from config import LEVELS
from database import get_lessons, get_user_lesson_progress, mark_lesson_completed
from utils.scoring import calculate_percentage
from utils.speech_service import synthesize_speech


def render_learning(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    default_level = profile.get("current_level", "Beginner")
    if default_level not in LEVELS:
        default_level = "Beginner"

    st.title("English Learning Academy")
    st.caption("Structured lessons with clear explanations, real-life examples, optional Tamil guidance, audio pronunciation, and practice checks.")

    progress_map = get_user_lesson_progress(user_id)
    all_lessons = get_lessons()

    # Level overview progress bar
    col_lvl, col_tamil = st.columns([2, 1])
    with col_lvl:
        selected_level = st.radio(
            "Choose Learning Level",
            LEVELS,
            index=LEVELS.index(default_level),
            horizontal=True,
        )
    with col_tamil:
        show_tamil = st.toggle(
            "Show Tamil Explanation (தமிழ் விளக்கம்)",
            value=bool(profile.get("tamil_support", 1)),
        )

    level_lessons = [l for l in all_lessons if l["level"] == selected_level]
    if not level_lessons:
        st.warning(f"No lessons found for {selected_level} level yet.")
        return

    done_in_level = sum(1 for l in level_lessons if progress_map.get(l["id"], {}).get("completed") == 1)
    level_pct = calculate_percentage(done_in_level, len(level_lessons))
    st.progress(level_pct / 100.0, text=f"{selected_level} Level Progress: {done_in_level} / {len(level_lessons)} lessons completed ({level_pct}%)")

    # Lesson selector
    lesson_labels = []
    for l in level_lessons:
        is_done = progress_map.get(l["id"], {}).get("completed") == 1
        mark = "[Completed]" if is_done else "[Pending]"
        lesson_labels.append(f"{l['module_order']}. {l['title']} {mark}")

    selected_idx = st.selectbox(
        "Select a Lesson",
        range(len(level_lessons)),
        format_func=lambda i: lesson_labels[i],
    )
    lesson = level_lessons[selected_idx]
    lesson_prog = progress_map.get(lesson["id"], {})
    is_completed = lesson_prog.get("completed") == 1

    st.divider()

    # Lesson Header
    h1, h2 = st.columns([3, 1])
    with h1:
        st.header(lesson["title"])
        st.caption(f"Level: {lesson['level']}  |  Reward: +{lesson['xp_reward']} XP")
    with h2:
        if is_completed:
            st.success(f"Completed (Practice: {lesson_prog.get('practice_score', 0)}%)")
        else:
            st.info("In Progress")

    # Objectives & Explanation
    with st.container(border=True):
        st.subheader("Learning Objectives")
        for obj in lesson["objectives"]:
            st.write(f"- {obj}")

        st.subheader("Lesson Explanation")
        st.write(lesson["explanation"])

        if show_tamil and lesson.get("tamil_explanation"):
            with st.expander("Tamil Explanation (தமிழ் விளக்கம்)", expanded=True):
                st.write(lesson["tamil_explanation"])

    # Examples + Audio Listen
    with st.container(border=True):
        st.subheader("Examples & Pronunciation")
        for idx, ex in enumerate(lesson["examples"]):
            ex_col1, ex_col2 = st.columns([4, 1])
            with ex_col1:
                st.write(f"**Example {idx + 1}:** {ex.get('english', '')}")
                if show_tamil and ex.get("tamil"):
                    st.caption(f"தமிழ்: {ex['tamil']}")
                if ex.get("note"):
                    st.caption(f"Tip: {ex['note']}")
            with ex_col2:
                if st.button("Listen", key=f"tts_ex_{lesson['id']}_{idx}"):
                    ok, audio_bytes, mime, info = synthesize_speech(ex.get("english", ""), prefix=f"lesson_{lesson['id']}_{idx}")
                    if ok and audio_bytes:
                        st.audio(audio_bytes, format=mime)
                    else:
                        st.warning(info)

    # Practice Activity
    with st.container(border=True):
        st.subheader("Practice Activity")
        activities = lesson.get("practice_activities", [])
        if not activities:
            st.info("No practice questions for this lesson. You can mark it complete directly.")
            if st.button("Mark Lesson Completed", type="primary", key=f"complete_only_{lesson['id']}"):
                first_time, badges = mark_lesson_completed(user_id, lesson["id"], 100.0, lesson["xp_reward"], lesson["title"])
                st.success("Lesson marked as completed!")
                if first_time:
                    st.toast(f"+{lesson['xp_reward']} XP earned!")
                for b in badges:
                    st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")
                st.rerun()
        else:
            with st.form(key=f"lesson_practice_form_{lesson['id']}"):
                user_answers = {}
                for q_idx, act in enumerate(activities):
                    st.write(f"**Q{q_idx + 1}. {act['prompt']}**")
                    user_answers[q_idx] = st.radio(
                        f"Select answer for Q{q_idx + 1}",
                        act["options"],
                        index=None,
                        key=f"l_q_{lesson['id']}_{q_idx}",
                        label_visibility="collapsed",
                    )
                submitted = st.form_submit_button("Check Practice & Complete Lesson", type="primary")

            if submitted:
                unanswered = [i + 1 for i, ans in user_answers.items() if ans is None]
                if unanswered:
                    st.warning(f"Please answer all practice questions before submitting (Missing: Q{', Q'.join(map(str, unanswered))}).")
                else:
                    correct_cnt = 0
                    for q_idx, act in enumerate(activities):
                        chosen = user_answers[q_idx]
                        expected = act["answer"]
                        if chosen == expected:
                            correct_cnt += 1
                            st.success(f"Q{q_idx + 1}: Correct! {act.get('explanation', '')}")
                        else:
                            st.error(f"Q{q_idx + 1}: You chose '{chosen}'. Correct answer: '{expected}'. {act.get('explanation', '')}")

                    pct = calculate_percentage(correct_cnt, len(activities))
                    st.info(f"Practice Score: **{correct_cnt} / {len(activities)} ({pct}%)**")
                    first_time, badges = mark_lesson_completed(
                        user_id=user_id,
                        lesson_id=lesson["id"],
                        practice_score=pct,
                        xp_reward=lesson["xp_reward"],
                        lesson_title=lesson["title"],
                    )
                    if first_time:
                        st.balloons()
                        st.success(f"Lesson completed! +{lesson['xp_reward']} XP awarded.")
                    else:
                        st.success("Practice updated and progress saved!")
                    for b in badges:
                        st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")
