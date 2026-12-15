"""Module 6: Marks and Performance Analytics with charts, comparisons, and personalized reports."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from database import get_listening_history, get_speaking_sessions, get_student_dashboard_data, get_test_results
from utils.ai_service import generate_personalized_study_plan, is_ai_configured
from utils.scoring import calculate_percentage, get_grade_label


def render_performance(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    include_tamil = bool(profile.get("tamil_support", 1))

    st.title("Marks & Performance Analytics")
    st.caption("Track subject-wise marks, test comparisons, learning curves, and generate personalized improvement reports.")

    dash = get_student_dashboard_data(user_id)
    tests = get_test_results(user_id)
    listening = get_listening_history(user_id)
    speaking = [s for s in get_speaking_sessions(user_id) if s["fluency_score"] is not None]

    if not tests and not listening:
        st.info("Take at least one examination or listening comprehension quiz to view detailed performance analytics.")
        return

    # Aggregate Marks Formula: Percentage = (Obtained Marks / Total Marks) * 100
    total_obtained = sum(r["obtained_marks"] for r in tests)
    total_max = sum(r["total_marks"] for r in tests)
    overall_pct = calculate_percentage(total_obtained, total_max)
    avg_pct = round(sum(r["percentage"] for r in tests) / len(tests), 2) if tests else 0.0
    highest_pct = max((r["percentage"] for r in tests), default=0.0)

    # Previous test comparison
    delta_txt = None
    if len(tests) >= 2:
        latest_pct = tests[0]["percentage"]
        prev_pct = tests[1]["percentage"]
        diff = round(latest_pct - prev_pct, 2)
        delta_txt = f"{diff:+}% vs previous test"

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Obtained Marks", f"{total_obtained:.1f}")
    k2.metric("Total Marks", f"{total_max:.1f}")
    k3.metric("Overall Percentage", f"{overall_pct}%", delta=delta_txt)
    k4.metric("Average Score", f"{avg_pct}%")
    k5.metric("Highest Score", f"{highest_pct}%")

    st.caption(f"Overall Academic Standing: **{get_grade_label(overall_pct)}**")
    st.divider()

    if tests:
        df_tests = pd.DataFrame(
            [
                {
                    "Attempt": len(tests) - idx,
                    "Subject": r["test_category"],
                    "Level": r["level"],
                    "Obtained Marks": r["obtained_marks"],
                    "Total Marks": r["total_marks"],
                    "Percentage": r["percentage"],
                    "Date": r["created_at"],
                }
                for idx, r in enumerate(tests)
            ]
        )

        c1, c2 = st.columns(2)
        with c1:
            with st.container(border=True):
                subj_df = (
                    df_tests.groupby("Subject", as_index=False)
                    .agg({"Obtained Marks": "sum", "Total Marks": "sum", "Percentage": "mean"})
                )
                subj_df["Weighted %"] = subj_df.apply(
                    lambda row: calculate_percentage(row["Obtained Marks"], row["Total Marks"]), axis=1
                )
                fig_subj = px.bar(
                    subj_df,
                    x="Subject",
                    y="Weighted %",
                    color="Subject",
                    title="Individual Subject Percentage",
                    color_discrete_sequence=["#5B4BDF", "#2563EB", "#7C3AED", "#0EA5E9", "#4F46E5", "#6366F1", "#3B82F6", "#8B5CF6"],
                )
                fig_subj.update_layout(yaxis_range=[0, 100], showlegend=False, height=340)
                st.plotly_chart(fig_subj, use_container_width=True)

        with c2:
            with st.container(border=True):
                trend_df = df_tests.sort_values("Attempt")
                fig_trend = px.line(
                    trend_df,
                    x="Attempt",
                    y="Percentage",
                    markers=True,
                    hover_data=["Subject", "Date"],
                    title="Test Score Progression Over Attempts",
                    color_discrete_sequence=["#5B4BDF"],
                )
                fig_trend.update_layout(yaxis_range=[0, 100], height=340)
                st.plotly_chart(fig_trend, use_container_width=True)

        st.subheader("Subject-Wise Marks Breakdown")
        st.dataframe(
            subj_df[["Subject", "Obtained Marks", "Total Marks", "Weighted %"]].round(2),
            use_container_width=True,
            hide_index=True,
        )

    if speaking:
        with st.container(border=True):
            st.subheader("Speaking Rubric Averages (out of 10)")
            avg_rubric = {
                "Skill": ["Fluency", "Grammar", "Vocabulary", "Pronunciation", "Sentence Formation"],
                "Score": [
                    round(sum(s["fluency_score"] or 0 for s in speaking) / len(speaking), 2),
                    round(sum(s["grammar_score"] or 0 for s in speaking) / len(speaking), 2),
                    round(sum(s["vocabulary_score"] or 0 for s in speaking) / len(speaking), 2),
                    round(sum(s["pronunciation_score"] or 0 for s in speaking) / len(speaking), 2),
                    round(sum(s["sentence_score"] or 0 for s in speaking) / len(speaking), 2),
                ],
            }
            fig_sp = px.bar(
                pd.DataFrame(avg_rubric),
                x="Skill",
                y="Score",
                title="AI Speaking Assessment Averages",
                color_discrete_sequence=["#2563EB"],
            )
            fig_sp.update_layout(yaxis_range=[0, 10], height=300)
            st.plotly_chart(fig_sp, use_container_width=True)

    # Personalized Performance Report
    st.subheader("Personalized Performance Report")
    weak_areas: list[str] = []
    if tests:
        for row in subj_df.to_dict("records"):
            if row["Weighted %"] < 70.0:
                weak_areas.append(f"{row['Subject']} ({row['Weighted %']}%)")
    if listening:
        avg_l = round(sum(l["percentage"] for l in listening) / len(listening), 1)
        if avg_l < 70.0:
            weak_areas.append(f"Listening Comprehension ({avg_l}%)")

    with st.container(border=True):
        st.write(f"**Student:** {dash['user']['full_name']} ({profile.get('current_level', 'Beginner')})")
        st.write(f"**Lessons Completed:** {dash['completed_lessons']} / {dash['total_lessons']}")
        st.write(f"**Speaking Practice:** {dash['speaking_minutes']} minutes")
        if weak_areas:
            st.warning(f"**Priority Focus Areas (<70%):** {', '.join(weak_areas)}")
        else:
            st.success("**Priority Focus Areas:** Strong scores across attempted subjects! Keep practicing consistently.")

        if st.button("Generate AI Study Recommendations (Gemini)", type="primary"):
            if not is_ai_configured():
                st.error("Configure `GEMINI_API_KEY` in `.env` to generate AI study recommendations.")
            else:
                with st.spinner("Creating personalized 7-day study plan..."):
                    ok, plan = generate_personalized_study_plan(dash, weak_areas, include_tamil=include_tamil)
                if ok:
                    st.write(plan)
                else:
                    st.error(plan)
