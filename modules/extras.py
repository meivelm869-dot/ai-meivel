"""Module 13: Extra Communication Features (Dictionary, Word of the Day, Daily Challenge, Grammar Ref, Notes, Revision, Weakness, Goals, Reminders, Feedback)."""

from __future__ import annotations

from datetime import date, timedelta
import streamlit as st

from database import (
    add_learning_goal,
    delete_learning_goal,
    delete_note,
    get_daily_challenge_attempt,
    get_learning_goals,
    get_lessons,
    get_notes,
    get_speaking_sessions,
    get_student_dashboard_data,
    get_student_feedback,
    get_test_results,
    get_user_lesson_progress,
    save_daily_challenge_attempt,
    save_note,
    submit_student_feedback,
)
from utils.ai_service import is_ai_configured, lookup_dictionary_word
from utils.scoring import calculate_percentage
from utils.seed_data import (
    BUILTIN_DICTIONARY,
    DAILY_CHALLENGES_POOL,
    GRAMMAR_REFERENCE,
    WORD_OF_THE_DAY_LIST,
)
from utils.speech_service import synthesize_speech


def render_extras(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    include_tamil = bool(profile.get("tamil_support", 1))

    st.title("Communication Toolkit & Study Hub")
    st.caption("Dictionary, Word of the Day, Daily Challenge, Grammar Reference, Personal Notes, Revision, Weakness Analysis, Goals, Reminders, and Feedback.")

    tabs = st.tabs(
        [
            "Word & Dictionary",
            "Daily Challenge",
            "Grammar Reference",
            "Personal Notes",
            "Revision & Weakness",
            "Goals & Reminders",
            "Student Feedback",
        ]
    )

    # 1. Word of the Day + English Dictionary
    with tabs[0]:
        day_index = date.today().toordinal() % len(WORD_OF_THE_DAY_LIST)
        wotd = WORD_OF_THE_DAY_LIST[day_index]
        with st.container(border=True):
            st.subheader(f"Word of the Day: {wotd['word']} ({wotd['pos']})")
            st.caption(f"Pronunciation: {wotd['phonetic']}")
            st.write(f"**Meaning:** {wotd['meaning']}")
            if include_tamil:
                st.write(f"**Tamil (தமிழ்):** {wotd['tamil']}")
            st.write(f"**Example:** {wotd['example']}")
            if st.button("Pronounce Word of the Day", key="tts_wotd"):
                ok_a, b_a, m_a, info_a = synthesize_speech(f"{wotd['word']}. {wotd['example']}", prefix="wotd")
                if ok_a and b_a:
                    st.audio(b_a, format=m_a)
                else:
                    st.warning(info_a)

        st.subheader("English Dictionary Lookup")
        query_word = st.text_input("Enter an English word or phrase", placeholder="e.g., articulate, fluency, confidence, negotiate")
        if st.button("Look Up Word", type="primary"):
            w_clean = query_word.strip().lower()
            if not w_clean:
                st.warning("Please enter a word to look up.")
            elif w_clean in BUILTIN_DICTIONARY:
                entry = BUILTIN_DICTIONARY[w_clean]
                with st.container(border=True):
                    st.subheader(f"{w_clean.title()} ({entry['pos']})")
                    st.caption(f"Phonetic: {entry['phonetic']}")
                    st.write(f"**Meaning:** {entry['meaning']}")
                    if include_tamil:
                        st.write(f"**Tamil Meaning:** {entry['tamil']}")
                    st.write(f"**Synonyms:** {', '.join(entry['synonyms'])}")
                    st.write(f"**Example:** {entry['example']}")
            else:
                if not is_ai_configured():
                    st.info("Word not in offline mini-dictionary. Configure `GEMINI_API_KEY` in `.env` for full AI dictionary lookup.")
                else:
                    with st.spinner(f"Looking up '{query_word}'..."):
                        ok_d, ans_d = lookup_dictionary_word(query_word.strip(), include_tamil=include_tamil)
                    if ok_d:
                        st.write(ans_d)
                    else:
                        st.error(ans_d)

            if w_clean:
                ok_a, b_a, m_a, _ = synthesize_speech(query_word.strip(), prefix="dict_word")
                if ok_a and b_a:
                    st.audio(b_a, format=m_a)

    # 2. Daily English Challenge
    with tabs[1]:
        today_str = date.today().isoformat()
        ch_idx = date.today().toordinal() % len(DAILY_CHALLENGES_POOL)
        challenge = DAILY_CHALLENGES_POOL[ch_idx]
        existing = get_daily_challenge_attempt(user_id, today_str)

        with st.container(border=True):
            st.subheader(f"Daily English Challenge ({today_str})")
            st.write(challenge["prompt"])
            if existing:
                if existing["is_correct"]:
                    st.success(f"Completed today! You answered correctly and earned +{existing['xp_awarded']} XP.")
                else:
                    st.info(f"Attempted today (+{existing['xp_awarded']} XP for participation). Verified answer: **{challenge['answer']}**")
                st.caption(challenge["explanation"])
            else:
                choice = st.radio("Select your answer", challenge["options"], index=None)
                if st.button("Submit Daily Challenge", type="primary"):
                    if choice is None:
                        st.warning("Please select an option.")
                    else:
                        is_corr = choice == challenge["answer"]
                        xp, badges = save_daily_challenge_attempt(user_id, today_str, is_corr)
                        if is_corr:
                            st.success(f"Correct! +{xp} XP awarded. {challenge['explanation']}")
                        else:
                            st.error(f"Not quite. Correct answer: '{challenge['answer']}'. (+{xp} participation XP). {challenge['explanation']}")
                        for b in badges:
                            st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")

    # 3. Grammar Reference
    with tabs[2]:
        search_g = st.text_input("Search Grammar Rules", placeholder="Filter by keyword (e.g., Tense, Preposition, Noun)...")
        for item in GRAMMAR_REFERENCE:
            if search_g.strip() and search_g.lower() not in (item["topic"] + item["rule"]).lower():
                continue
            with st.expander(item["topic"], expanded=True):
                st.write(f"**Rule:** {item['rule']}")
                if include_tamil:
                    st.caption(f"தமிழ்: {item['tamil']}")
                st.info(f"**Example:** {item['example']}")

    # 4. Personal Notes
    with tabs[3]:
        with st.form("add_note_form"):
            n_col1, n_col2 = st.columns([2, 1])
            n_title = n_col1.text_input("Note Title", placeholder="e.g., Interview Vocabulary List")
            n_cat = n_col2.selectbox("Category", ["Grammar", "Vocabulary", "Speaking", "Interview", "General"])
            n_content = st.text_area("Note Content", height=120, placeholder="Write rules, new words, or sample sentences...")
            n_save = st.form_submit_button("Save Note", type="primary")
        if n_save:
            if not n_title.strip() or not n_content.strip():
                st.warning("Please fill in both title and note content.")
            else:
                save_note(user_id, n_title.strip(), n_cat, n_content.strip())
                st.success("Note saved!")
                st.rerun()

        notes = get_notes(user_id)
        if not notes:
            st.info("No personal notes yet.")
        else:
            for note in notes:
                with st.container(border=True):
                    hc1, hc2 = st.columns([4, 1])
                    hc1.subheader(f"{note['title']} ({note['category']})")
                    hc1.caption(f"Updated: {note['updated_at']}")
                    if hc2.button("Delete", key=f"del_note_{note['id']}"):
                        delete_note(note["id"], user_id)
                        st.rerun()
                    st.write(note["content"])

    # 5. Revision Centre & Weakness Analysis
    with tabs[4]:
        st.subheader("Weakness Analysis")
        tests = get_test_results(user_id)
        speaking = [s for s in get_speaking_sessions(user_id) if s["fluency_score"] is not None]

        if not tests and not speaking:
            st.info("Complete at least one test or AI speaking evaluation to unlock weakness analysis.")
        else:
            if tests:
                by_cat: dict[str, list[float]] = {}
                wrong_items: list[dict] = []
                for t in tests:
                    by_cat.setdefault(t["test_category"], []).append(t["percentage"])
                    for d in t["details"]:
                        if not d.get("is_correct"):
                            wrong_items.append({"exam": t["test_category"], **d})

                cat_avgs = sorted(
                    ((cat, round(sum(vals) / len(vals), 1)) for cat, vals in by_cat.items()),
                    key=lambda x: x[1],
                )
                for cat, avg in cat_avgs:
                    if avg < 70:
                        st.warning(f"**Needs Focus:** {cat} — Average {avg}%")
                    else:
                        st.success(f"**Strong:** {cat} — Average {avg}%")

                st.subheader("Revision Centre: Mistakes to Review")
                if not wrong_items:
                    st.success("Zero incorrect test questions recorded so far!")
                else:
                    for w in wrong_items[:15]:
                        with st.expander(f"[{w['exam']}] {w['question_text'][:85]}"):
                            st.write(f"**Your Answer:** {w['user_answer']}")
                            st.write(f"**Verified Correct Answer:** {w['correct_answer']}")
                            st.caption(f"Explanation: {w['explanation']}")

        st.subheader("Completed Lessons Quick Revision")
        lessons = get_lessons()
        prog = get_user_lesson_progress(user_id)
        done_lessons = [l for l in lessons if prog.get(l["id"], {}).get("completed") == 1]
        if not done_lessons:
            st.info("Completed lessons will appear here for quick revision.")
        else:
            for l in done_lessons:
                with st.expander(f"[{l['level']}] {l['title']}"):
                    st.write(l["explanation"])

    # 6. Daily Learning Goals & Progress Reminders
    with tabs[5]:
        st.subheader("Progress Reminders")
        dash = get_student_dashboard_data(user_id)
        reminders = []
        if dash["today_xp"] < dash["profile"].get("daily_xp_goal", 100):
            need = dash["profile"].get("daily_xp_goal", 100) - dash["today_xp"]
            reminders.append(f"Earn **{need} more XP** today to hit your daily XP goal.")
        if not get_daily_challenge_attempt(user_id, date.today().isoformat()):
            reminders.append("Complete today's **Daily English Challenge** for +30 XP.")
        if dash["completed_lessons"] < dash["total_lessons"]:
            reminders.append("Continue your next structured lesson in **English Learning**.")
        if dash["test_count"] == 0:
            reminders.append("Take your first baseline assessment in **Tests & Exams**.")

        if not reminders:
            st.success("All daily milestones are on track! Great consistency!")
        else:
            for rem in reminders:
                st.info(rem)

        st.subheader("Personal Learning Goals")
        with st.form("add_goal_form"):
            g1, g2, g3, g4 = st.columns(4)
            g_title = g1.text_input("Goal Title", placeholder="e.g., Reach 500 XP")
            g_type = g2.selectbox("Metric", ["xp", "lessons", "speaking_minutes", "tests"])
            g_target = g3.number_input("Target Value", min_value=1, max_value=10000, value=300)
            g_due = g4.date_input("Target Date", value=date.today() + timedelta(days=14))
            g_sub = st.form_submit_button("Add Learning Goal", type="primary")
        if g_sub:
            if not g_title.strip():
                st.warning("Enter a goal title.")
            else:
                add_learning_goal(user_id, g_title.strip(), g_type, int(g_target), g_due.isoformat())
                st.success("Goal created!")
                st.rerun()

        goals = get_learning_goals(user_id)
        for g in goals:
            with st.container(border=True):
                gc1, gc2 = st.columns([4, 1])
                pct = calculate_percentage(g["current_value"], max(1, g["target_value"]))
                gc1.write(f"**{g['goal_title']}** ({g['target_type']} — Due {g['due_date']}) — **{g['status'].upper()}**")
                gc1.progress(min(1.0, pct / 100.0), text=f"{g['current_value']} / {g['target_value']} ({pct}%)")
                if gc2.button("Remove", key=f"del_goal_{g['id']}"):
                    delete_learning_goal(g["id"], user_id)
                    st.rerun()

    # 7. Student Feedback Section
    with tabs[6]:
        st.subheader("Share Your Feedback")
        with st.form("student_feedback_form"):
            f1, f2 = st.columns(2)
            fb_cat = f1.selectbox("Feedback Area", ["Lessons & Curriculum", "AI English Tutor", "Voice & Speaking", "Tests & Exams", "Video Lessons", "General App Experience"])
            fb_rating = f2.slider("Satisfaction Rating (1-5)", min_value=1, max_value=5, value=5)
            fb_msg = st.text_area("Comments or Suggestions", placeholder="Tell us what helped you or what we should improve...")
            fb_sub = st.form_submit_button("Submit Feedback", type="primary")
        if fb_sub:
            if not fb_msg.strip():
                st.warning("Please enter your feedback message.")
            else:
                submit_student_feedback(user_id, fb_rating, fb_cat, fb_msg.strip())
                st.success("Thank you! Your feedback has been recorded.")
                st.rerun()

        my_fb = get_student_feedback(user_id=user_id)
        if my_fb:
            st.subheader("Your Submitted Feedback")
            for item in my_fb:
                st.write(f"- **[{item['category']} | {item['rating']}/5]** {item['message']} *({item['created_at'][:10]})*")
