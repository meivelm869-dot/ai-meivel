"""Module 14: Role-Based Admin Dashboard for managing students, lessons, tests, audio, videos, and analytics."""

from __future__ import annotations

import json
import pandas as pd
import plotly.express as px
import streamlit as st

from config import EXAM_CATEGORIES, LEVELS, VIDEOS_DIR
from database import (
    add_lesson,
    add_listening_lesson,
    add_question,
    add_video_lesson,
    delete_lesson,
    delete_question,
    delete_video_lesson,
    get_all_students_overview,
    get_lessons,
    get_listening_lessons,
    get_questions,
    get_student_feedback,
    get_video_lessons,
    toggle_user_active,
)
from modules.video_lessons import VIDEO_CATEGORIES
from utils.speech_service import synthesize_speech


def render_admin(user_session: dict) -> None:
    if user_session.get("role") != "admin":
        st.error("Access Denied: Administrator privileges are required to view this section.")
        return

    st.title("Admin Control Center")
    st.caption("Manage registered students, curriculum lessons, exam question bank, listening audio, video lessons, and academy analytics.")

    students_all = get_all_students_overview()
    students = [s for s in students_all if s["role"] == "student"]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Registered Students", len(students))
    k2.metric("Total Lessons", len(get_lessons()))
    k3.metric("Exam Questions", len(get_questions()))
    k4.metric("Video & Audio Assets", len(get_video_lessons()) + len(get_listening_lessons()))

    tabs = st.tabs(
        [
            "Students & Analytics",
            "Manage Lessons",
            "Manage Questions",
            "Manage Listening Audio",
            "Manage Video Lessons",
            "Student Feedback",
        ]
    )

    # 1. Students & Performance Statistics
    with tabs[0]:
        if not students:
            st.info("No students registered yet.")
        else:
            df_s = pd.DataFrame(students)
            st.subheader("Student Directory & Performance")
            display_cols = [
                "id",
                "full_name",
                "username",
                "email",
                "current_level",
                "total_xp",
                "completed_lessons",
                "tests_taken",
                "avg_percentage",
                "speaking_minutes",
                "streak_days",
                "is_active",
            ]
            st.dataframe(df_s[display_cols], use_container_width=True, hide_index=True)

            csv_bytes = df_s[display_cols].to_csv(index=False).encode("utf-8")
            st.download_button(
                "Export Student Performance CSV",
                data=csv_bytes,
                file_name="speakpro_student_performance.csv",
                mime="text/csv",
            )

            c1, c2 = st.columns(2)
            with c1:
                fig_lvl = px.pie(df_s, names="current_level", title="Students by Current Level", color_discrete_sequence=["#5B4BDF", "#2563EB", "#7C3AED"])
                st.plotly_chart(fig_lvl, use_container_width=True)
            with c2:
                fig_xp = px.bar(df_s.head(10), x="full_name", y="total_xp", title="Top Students by XP", color_discrete_sequence=["#5B4BDF"])
                st.plotly_chart(fig_xp, use_container_width=True)

            st.subheader("Account Status Management")
            sel_u = st.selectbox(
                "Select Student Account",
                students,
                format_func=lambda s: f"{s['full_name']} (@{s['username']}) - {'Active' if s['is_active'] else 'Inactive'}",
            )
            if sel_u:
                new_state = 0 if sel_u["is_active"] else 1
                btn_label = "Deactivate Account" if sel_u["is_active"] else "Reactivate Account"
                if st.button(btn_label):
                    toggle_user_active(sel_u["id"], new_state)
                    st.success("Account status updated.")
                    st.rerun()

    # 2. Manage Lessons
    with tabs[1]:
        st.subheader("Add New Learning Lesson")
        with st.form("admin_add_lesson"):
            l1, l2, l3 = st.columns([1, 1, 2])
            lvl = l1.selectbox("Level", LEVELS)
            order = l2.number_input("Module Order", min_value=1, max_value=100, value=10)
            title = l3.text_input("Lesson Title")
            objectives_raw = st.text_area("Learning Objectives (one per line)")
            explanation = st.text_area("English Explanation")
            tamil_exp = st.text_area("Tamil Explanation (தமிழ் விளக்கம்)")
            ex_en = st.text_input("Example Sentence (English)")
            ex_ta = st.text_input("Example Translation (Tamil)")
            q_prompt = st.text_input("Sample Practice Question Prompt (optional)")
            q_opts = st.text_input("Practice Options (comma-separated)", placeholder="Option A, Option B, Option C, Option D")
            q_ans = st.text_input("Correct Practice Answer")
            xp_rew = st.number_input("XP Reward", min_value=10, max_value=200, value=60)
            sub_l = st.form_submit_button("Create Lesson", type="primary")

        if sub_l:
            if not title.strip() or not explanation.strip():
                st.warning("Lesson title and explanation are required.")
            else:
                objs = [o.strip() for o in objectives_raw.splitlines() if o.strip()] or ["Understand key concepts."]
                examples = [{"english": ex_en.strip(), "tamil": ex_ta.strip(), "note": ""}] if ex_en.strip() else []
                opts_list = [o.strip() for o in q_opts.split(",") if o.strip()]
                practice = (
                    [{"prompt": q_prompt.strip(), "options": opts_list, "answer": q_ans.strip(), "explanation": "Verified by admin."}]
                    if q_prompt.strip() and len(opts_list) >= 2 and q_ans.strip()
                    else []
                )
                add_lesson(lvl, int(order), title.strip(), objs, explanation.strip(), tamil_exp.strip(), examples, practice, int(xp_rew), user_session["user_id"])
                st.success(f"Lesson '{title}' added!")
                st.rerun()

        st.subheader("Existing Lessons")
        lessons = get_lessons()
        for les in lessons:
            c_a, c_b = st.columns([5, 1])
            c_a.write(f"**[{les['level']} #{les['module_order']}]** {les['title']} (+{les['xp_reward']} XP)")
            if c_b.button("Delete", key=f"adm_del_les_{les['id']}"):
                delete_lesson(les["id"])
                st.rerun()

    # 3. Manage Questions
    with tabs[2]:
        st.subheader("Add Exam Question")
        with st.form("admin_add_question"):
            q1, q2, q3, q4 = st.columns(4)
            q_cat = q1.selectbox("Exam Category", EXAM_CATEGORIES)
            q_lvl = q2.selectbox("Level", LEVELS, key="adm_qlvl")
            q_type = q3.selectbox("Question Type", ["mcq", "fill_blank", "sentence_correction"])
            q_marks = q4.number_input("Marks", min_value=1, max_value=5, value=1)
            q_passage = st.text_area("Reading/Listening Passage (optional)")
            q_text = st.text_area("Question Text")
            q_opts_raw = st.text_input("MCQ Options (comma-separated; leave empty for fill_blank/sentence_correction)")
            q_corr = st.text_input("Verified Correct Answer")
            q_exp = st.text_input("Answer Explanation")
            sub_q = st.form_submit_button("Add Question", type="primary")

        if sub_q:
            opts = [o.strip() for o in q_opts_raw.split(",") if o.strip()]
            if not q_text.strip() or not q_corr.strip() or not q_exp.strip():
                st.warning("Question text, correct answer, and explanation are required.")
            elif q_type == "mcq" and q_corr.strip() not in opts:
                st.error("For MCQ questions, the verified correct answer must match one of the comma-separated options.")
            else:
                add_question(q_cat, q_lvl, q_type, q_text.strip(), opts if q_type == "mcq" else [], q_corr.strip(), q_exp.strip(), int(q_marks), q_passage.strip())
                st.success("Question added to exam bank!")
                st.rerun()

        st.subheader("Question Bank")
        qs = get_questions()
        for q in qs[:40]:
            c_a, c_b = st.columns([5, 1])
            c_a.write(f"**[{q['category']} | {q['level']} | {q['question_type']}]** {q['question_text'][:100]} -> `{q['correct_answer']}`")
            if c_b.button("Delete", key=f"adm_del_q_{q['id']}"):
                delete_question(q["id"])
                st.rerun()

    # 4. Manage Listening Audio
    with tabs[3]:
        st.subheader("Add Listening Audio Lesson")
        with st.form("admin_add_listening"):
            a1, a2, a3 = st.columns(3)
            a_lvl = a1.selectbox("Level", LEVELS, key="adm_alvl")
            a_cat = a2.selectbox("Category", ["Audio Lesson", "Daily Conversation"])
            a_xp = a3.number_input("XP Reward", min_value=10, max_value=150, value=40)
            a_title = st.text_input("Audio Lesson Title")
            a_transcript = st.text_area("Audio Script / Transcript (auto-synthesized if no file uploaded)")
            a_tamil = st.text_area("Tamil Summary")
            a_q = st.text_input("Comprehension Question")
            a_opts = st.text_input("Options (comma-separated)")
            a_ans = st.text_input("Correct Answer")
            a_sub = st.form_submit_button("Add Listening Lesson", type="primary")

        if a_sub:
            opts = [o.strip() for o in a_opts.split(",") if o.strip()]
            if not a_title.strip() or not a_transcript.strip():
                st.warning("Title and transcript are required.")
            else:
                questions = (
                    [{"question": a_q.strip(), "options": opts, "answer": a_ans.strip(), "explanation": "From audio transcript."}]
                    if a_q.strip() and len(opts) >= 2 and a_ans.strip()
                    else []
                )
                ok_s, _, _, p_or_err = synthesize_speech(a_transcript.strip(), prefix="adm_listen")
                audio_rel = ""
                if ok_s:
                    from config import BASE_DIR
                    from pathlib import Path
                    try:
                        audio_rel = str(Path(p_or_err).relative_to(BASE_DIR))
                    except Exception:
                        audio_rel = ""
                add_listening_lesson(a_lvl, a_cat, a_title.strip(), a_transcript.strip(), a_tamil.strip(), audio_rel, questions, int(a_xp))
                st.success("Listening lesson added!")
                st.rerun()

        for ll in get_listening_lessons():
            st.write(f"- **[{ll['level']} | {ll['category']}]** {ll['title']} ({len(ll['questions'])} questions)")

    # 5. Manage Video Lessons
    with tabs[4]:
        st.subheader("Add Video Lesson")
        with st.form("admin_add_video"):
            v1, v2 = st.columns(2)
            v_lvl = v1.selectbox("Level", LEVELS, key="adm_vlvl")
            v_cat = v2.selectbox("Category", [c for c in VIDEO_CATEGORIES if c != "All"])
            v_title = st.text_input("Video Title")
            v_desc = st.text_area("Short Description")
            v_url = st.text_input("Video URL (YouTube or MP4 URL)", placeholder="https://www.youtube.com/watch?v=...")
            v_file = st.file_uploader("Or Upload Local MP4/WebM Video", type=["mp4", "webm"])
            v_transcript = st.text_area("Video Transcript / Key Summary")
            v_q = st.text_input("Comprehension Question")
            v_opts = st.text_input("Question Options (comma-separated)")
            v_ans = st.text_input("Verified Answer")
            v_sub = st.form_submit_button("Save Video Lesson", type="primary")

        if v_sub:
            if not v_title.strip() or not v_transcript.strip():
                st.warning("Video title and transcript are required.")
            else:
                src = v_url.strip()
                if v_file is not None:
                    dest = VIDEOS_DIR / v_file.name
                    dest.write_bytes(v_file.getvalue())
                    src = f"data/videos/{v_file.name}"
                if not src:
                    st.warning("Provide either a Video URL or upload a local video file.")
                else:
                    opts = [o.strip() for o in v_opts.split(",") if o.strip()]
                    qs = (
                        [{"question": v_q.strip(), "options": opts, "answer": v_ans.strip(), "explanation": "From video lesson."}]
                        if v_q.strip() and len(opts) >= 2 and v_ans.strip()
                        else []
                    )
                    add_video_lesson(v_lvl, v_cat, v_title.strip(), v_desc.strip(), src, v_transcript.strip(), qs)
                    st.success("Video lesson published!")
                    st.rerun()

        st.subheader("Published Video Lessons")
        for vid in get_video_lessons():
            vc1, vc2 = st.columns([5, 1])
            vc1.write(f"**[{vid['level']} | {vid['category']}]** {vid['title']}")
            if vc2.button("Delete", key=f"adm_del_vid_{vid['id']}"):
                delete_video_lesson(vid["id"])
                st.rerun()

    # 6. Student Feedback
    with tabs[5]:
        fb_list = get_student_feedback()
        if not fb_list:
            st.info("No student feedback submitted yet.")
        else:
            st.dataframe(
                pd.DataFrame(fb_list)[["full_name", "username", "category", "rating", "message", "created_at"]],
                use_container_width=True,
                hide_index=True,
            )
