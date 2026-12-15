"""Module 5: Test and Examination System with 8 exam types, timer, AI question generation, and auto-grading."""

from __future__ import annotations

import time
import pandas as pd
import streamlit as st

from config import EXAM_CATEGORIES, LEVELS
from database import add_question, get_questions, get_test_results, save_test_result
from utils.ai_service import generate_verified_questions, is_ai_configured
from utils.scoring import get_grade_label, grade_question_set
from utils.speech_service import synthesize_speech


def render_tests(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    default_level = profile.get("current_level", "Beginner")
    if default_level not in LEVELS:
        default_level = "Beginner"

    st.title("Tests & Examinations")
    st.caption("Timed English assessments with MCQ, fill-in-the-blank, sentence correction, verified answers, and AI-generated practice sets.")

    tab_take, tab_ai_gen, tab_history = st.tabs(["Take Examination", "Generate AI Practice Set", "Test History"])

    with tab_take:
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
            exam_category = c1.selectbox("Examination Type", EXAM_CATEGORIES)
            exam_level = c2.selectbox("Level Filter", ["All"] + LEVELS, index=(["All"] + LEVELS).index(default_level))
            time_limit_mins = c3.number_input("Time Limit (mins)", min_value=2, max_value=60, value=10)
            start_btn = c4.button("Start / Reset Exam", type="primary", use_container_width=True)

        if start_btn or "active_exam" not in st.session_state:
            questions = get_questions(category=exam_category, level=exam_level)
            if not questions and exam_level != "All":
                questions = get_questions(category=exam_category, level="All")
            if start_btn:
                if not questions:
                    st.warning("No verified questions available for this exam yet. Generate an AI set in the next tab or ask an admin to add questions.")
                else:
                    st.session_state["active_exam"] = {
                        "category": exam_category,
                        "level": exam_level if exam_level != "All" else default_level,
                        "questions": questions,
                        "start_ts": time.time(),
                        "time_limit_sec": int(time_limit_mins) * 60,
                        "submitted_result": None,
                    }
                    st.rerun()

        active = st.session_state.get("active_exam")
        if not active:
            st.info("Choose your examination type, level, and time limit above, then click **Start / Reset Exam**.")
        else:
            elapsed = int(time.time() - active["start_ts"])
            remaining = max(0, active["time_limit_sec"] - elapsed)
            mins_rem, secs_rem = divmod(remaining, 60)

            t1, t2, t3 = st.columns(3)
            t1.metric("Active Exam", active["category"])
            t2.metric("Questions", len(active["questions"]))
            t3.metric("Timer Status", f"{mins_rem:02d}:{secs_rem:02d} left" if remaining > 0 else "Time Up!")

            if remaining == 0 and not active.get("submitted_result"):
                st.warning("Your configured exam timer has elapsed! You can still submit now to record your score (elapsed time will be noted).")

            # Render questions
            if active.get("submitted_result") is None:
                with st.form("exam_submission_form"):
                    user_answers: dict[int, str] = {}
                    shown_passages: set[str] = set()

                    for idx, q in enumerate(active["questions"]):
                        passage = (q.get("passage") or "").strip()
                        if passage and passage not in shown_passages:
                            shown_passages.add(passage)
                            with st.container(border=True):
                                if active["category"] == "Listening Test":
                                    st.write("**Audio Prompt / Transcript Reference:**")
                                    st.caption("Click 'Play Audio' below the form or listen if synthesized.")
                                else:
                                    st.write("**Reading Passage:**")
                                    st.write(passage)

                        q_type = q["question_type"]
                        st.write(f"**Q{idx + 1}** *({q_type.replace('_', ' ').title()} | {q['marks']} mark{'s' if q['marks'] > 1 else ''})*: {q['question_text']}")
                        if q_type == "mcq":
                            user_answers[idx] = st.radio(
                                f"Q{idx + 1} options",
                                q["options"],
                                index=None,
                                key=f"exam_q_{idx}",
                                label_visibility="collapsed",
                            ) or ""
                        elif q_type == "fill_blank":
                            user_answers[idx] = st.text_input(
                                f"Fill in the blank for Q{idx + 1}",
                                key=f"exam_q_{idx}",
                                placeholder="Type the missing word or phrase...",
                            )
                        else:
                            user_answers[idx] = st.text_input(
                                f"Write the corrected sentence for Q{idx + 1}",
                                key=f"exam_q_{idx}",
                                placeholder="Type the complete corrected sentence...",
                            )
                        st.divider()

                    submit_exam = st.form_submit_button("Submit Examination", type="primary")

                # Audio helper outside form for Listening Test passages
                if active["category"] == "Listening Test":
                    passages = [q.get("passage", "") for q in active["questions"] if q.get("passage")]
                    if passages:
                        with st.expander("Play Listening Test Audio Clips"):
                            for p_idx, p_text in enumerate(dict.fromkeys(passages)):
                                st.write(f"Clip {p_idx + 1}")
                                ok, audio_bytes, mime, info = synthesize_speech(p_text, prefix=f"exam_clip_{p_idx}")
                                if ok and audio_bytes:
                                    st.audio(audio_bytes, format=mime)
                                else:
                                    st.caption(f"Audio unavailable ({info}). Transcript: {p_text}")

                if submit_exam:
                    time_taken = int(time.time() - active["start_ts"])
                    graded = grade_question_set(active["questions"], user_answers)
                    pct, badges = save_test_result(
                        user_id=user_id,
                        test_category=active["category"],
                        level=active["level"],
                        total_marks=graded["total_marks"],
                        obtained_marks=graded["obtained_marks"],
                        time_taken_seconds=time_taken,
                        details=graded["details"],
                    )
                    graded["time_taken"] = time_taken
                    graded["badges"] = badges
                    active["submitted_result"] = graded
                    st.rerun()
            else:
                res = active["submitted_result"]
                st.success(f"Examination Submitted! Grade: **{get_grade_label(res['percentage'])}**")
                r1, r2, r3, r4 = st.columns(4)
                r1.metric("Obtained Marks", res["obtained_marks"])
                r2.metric("Total Marks", res["total_marks"])
                r3.metric("Percentage", f"{res['percentage']}%")
                r4.metric("Time Taken", f"{res['time_taken']} sec")

                for b in res.get("badges", []):
                    st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")

                st.subheader("Detailed Answer Review")
                for item in res["details"]:
                    with st.container(border=True):
                        if item["is_correct"]:
                            st.success(f"Q{item['index']}: Correct ({item['marks_awarded']}/{item['max_marks']} marks)")
                        else:
                            st.error(f"Q{item['index']}: Incorrect (0/{item['max_marks']} marks)")
                        st.write(f"**Question:** {item['question_text']}")
                        st.write(f"**Your Answer:** {item['user_answer']}")
                        st.write(f"**Verified Correct Answer:** {item['correct_answer']}")
                        st.caption(f"Explanation: {item['explanation']}")

                if st.button("Take Another Test"):
                    del st.session_state["active_exam"]
                    st.rerun()

    with tab_ai_gen:
        st.subheader("AI Question Set Generator (Google Gemini)")
        st.write("Generate fresh, verified English exam questions tailored to your chosen category and level, and save them directly to the exam bank.")
        if not is_ai_configured():
            st.warning("Configure `GEMINI_API_KEY` in `.env` to generate new AI question sets.")

        with st.form("ai_q_gen_form"):
            g1, g2, g3 = st.columns(3)
            gen_cat = g1.selectbox("Category", EXAM_CATEGORIES, key="gen_cat")
            gen_lvl = g2.selectbox("Level", LEVELS, index=LEVELS.index(default_level), key="gen_lvl")
            gen_cnt = g3.slider("Number of Questions", min_value=3, max_value=10, value=5)
            topic_hint = st.text_input("Optional Topic Focus", placeholder="e.g., Prepositions, Workplace Emails, Phrasal Verbs")
            gen_btn = st.form_submit_button("Generate & Save Verified Questions", type="primary")

        if gen_btn:
            with st.spinner("Generating and verifying questions with Gemini AI..."):
                ok, questions, msg = generate_verified_questions(gen_cat, gen_lvl, gen_cnt, topic_hint)
            if not ok:
                st.error(msg)
            else:
                for q in questions:
                    add_question(
                        category=q["category"],
                        level=q["level"],
                        question_type=q["question_type"],
                        question_text=q["question_text"],
                        options=q["options"],
                        correct_answer=q["correct_answer"],
                        explanation=q["explanation"],
                        marks=q["marks"],
                        passage=q["passage"],
                        is_ai_generated=1,
                    )
                st.success(f"{msg} Saved to the **{gen_cat} ({gen_lvl})** bank!")
                for i, q in enumerate(questions, 1):
                    with st.expander(f"Preview Q{i}: {q['question_text'][:80]}"):
                        st.write(f"**Type:** {q['question_type']} | **Marks:** {q['marks']}")
                        if q["options"]:
                            st.write("**Options:**", q["options"])
                        st.write(f"**Verified Answer:** {q['correct_answer']}")
                        st.caption(q["explanation"])

    with tab_history:
        history = get_test_results(user_id)
        if not history:
            st.info("No test submissions recorded yet.")
            return
        df = pd.DataFrame(
            [
                {
                    "Exam": r["test_category"],
                    "Level": r["level"],
                    "Obtained": r["obtained_marks"],
                    "Total": r["total_marks"],
                    "Percentage": f"{r['percentage']}%",
                    "Time (s)": r["time_taken_seconds"],
                    "Date": r["created_at"],
                }
                for r in history
            ]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)

        sel_idx = st.selectbox(
            "Inspect Past Submission Details",
            range(len(history)),
            format_func=lambda i: f"{history[i]['test_category']} ({history[i]['percentage']}%) - {history[i]['created_at']}",
        )
        chosen_res = history[sel_idx]
        for item in chosen_res["details"]:
            status_txt = "Correct" if item["is_correct"] else "Incorrect"
            st.write(f"- **Q{item['index']} [{status_txt}]**: {item['question_text']} | Your answer: `{item['user_answer']}` | Correct: `{item['correct_answer']}`")
