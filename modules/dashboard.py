"""Module 2: Student Dashboard – overview of real progress, XP, streaks, badges, and weekly charts."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from database import get_student_dashboard_data, get_test_results
from utils.scoring import calculate_percentage


def render_dashboard(user_session: dict) -> None:
    user_id = user_session["user_id"]
    data = get_student_dashboard_data(user_id)
    profile = data["profile"]
    user = data["user"]

    st.title(f"Welcome back, {user['full_name']}")
    st.caption(
        f"Level: {profile.get('current_level', 'Beginner')}  |  "
        f"XP Rank: {data['xp_tier']}  |  "
        f"Daily Goal: {profile.get('daily_goal_minutes', 20)} mins / {profile.get('daily_xp_goal', 100)} XP"
    )

    # Top KPI Row 1
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Current English Level", profile.get("current_level", "Beginner"))
    c2.metric("Total XP Points", f"{data['total_xp']:,}", delta=f"+{data['today_xp']} today")
    c3.metric("Completed Lessons", f"{data['completed_lessons']} / {data['total_lessons']}")
    c4.metric("Learning Streak", f"{profile.get('streak_days', 0)} days")

    # Top KPI Row 2
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Test Marks", f"{data['total_obtained_marks']} / {data['total_possible_marks']}")
    m2.metric("Average Percentage", f"{data['avg_test_percentage']}%")
    m3.metric("Speaking Practice Time", f"{data['speaking_minutes']} mins")
    m4.metric("Listening Progress", f"{data['listening_progress_pct']}%", delta=f"{data['listening_done']}/{data['total_listening']} tracks")

    st.divider()

    # Goal & XP Tier Progress Bars
    col_left, col_right = st.columns(2)
    with col_left:
        with st.container(border=True):
            st.subheader("Daily XP Goal")
            xp_goal = max(1, int(profile.get("daily_xp_goal", 100)))
            pct_today = calculate_percentage(data["today_xp"], xp_goal)
            st.progress(min(1.0, pct_today / 100.0), text=f"{data['today_xp']} / {xp_goal} XP earned today ({pct_today}%)")

            st.subheader("Curriculum Completion")
            lesson_pct = calculate_percentage(data["completed_lessons"], max(1, data["total_lessons"]))
            st.progress(min(1.0, lesson_pct / 100.0), text=f"{data['completed_lessons']} of {data['total_lessons']} lessons completed ({lesson_pct}%)")

    with col_right:
        with st.container(border=True):
            st.subheader("Student Profile Summary")
            st.write(f"**Username:** @{user['username']}")
            st.write(f"**Email:** {user['email']}")
            st.write(f"**Tamil Explanations:** {'Enabled' if profile.get('tamil_support', 1) else 'Off'}")
            st.write(f"**Member Since:** {str(user['created_at'])[:10]}")
            if data["next_tier_name"]:
                remaining = max(0, data["next_tier_xp"] - data["total_xp"])
                st.info(f"{remaining} XP needed to reach **{data['next_tier_name']}** tier.")
            else:
                st.success("You have reached the highest XP rank: **Expert**!")

    # Weekly Progress Charts
    st.subheader("Weekly Learning Progress")
    weekly_df = pd.DataFrame(data["weekly_activity"])

    ch1, ch2 = st.columns(2)
    with ch1:
        with st.container(border=True):
            fig_xp = px.bar(
                weekly_df,
                x="date",
                y="xp",
                title="Daily XP Earned (Last 7 Days)",
                labels={"date": "Date", "xp": "XP Points"},
                color_discrete_sequence=["#5B4BDF"],
            )
            fig_xp.update_layout(height=300, margin=dict(l=20, r=20, t=45, b=20))
            st.plotly_chart(fig_xp, use_container_width=True)

    with ch2:
        with st.container(border=True):
            fig_spk = px.area(
                weekly_df,
                x="date",
                y="speaking_minutes",
                title="Speaking Practice Minutes (Last 7 Days)",
                labels={"date": "Date", "speaking_minutes": "Minutes"},
                color_discrete_sequence=["#2563EB"],
            )
            fig_spk.update_layout(height=300, margin=dict(l=20, r=20, t=45, b=20))
            st.plotly_chart(fig_spk, use_container_width=True)

    # Recent Test Trend & Badges
    b_col, t_col = st.columns(2)
    with b_col:
        with st.container(border=True):
            st.subheader("Achievement Badges")
            badges = data["badges"]
            if not badges:
                st.info("Complete lessons, tests, or speaking sessions to unlock your first real achievement badge!")
            else:
                for b in badges[:6]:
                    st.write(f"{b['icon']} **{b['badge_name']}** — {b['description']} *(Earned {b['earned_at'][:10]})*")

    with t_col:
        with st.container(border=True):
            st.subheader("Recent Test Scores")
            recent_tests = get_test_results(user_id)[:5]
            if not recent_tests:
                st.info("No tests attempted yet. Visit **Tests & Exams** to take your first assessment.")
            else:
                df_t = pd.DataFrame(
                    [
                        {
                            "Test": r["test_category"],
                            "Level": r["level"],
                            "Marks": f"{r['obtained_marks']}/{r['total_marks']}",
                            "Score %": r["percentage"],
                            "Date": r["created_at"][:10],
                        }
                        for r in recent_tests
                    ]
                )
                st.dataframe(df_t, use_container_width=True, hide_index=True)

    # Quick Navigation
    st.subheader("Quick Actions")
    qa1, qa2, qa3, qa4 = st.columns(4)
    if qa1.button("Continue Learning", use_container_width=True):
        st.session_state["nav_page"] = "English Learning"
        st.rerun()
    if qa2.button("Practice Speaking", use_container_width=True):
        st.session_state["nav_page"] = "Voice & Speaking"
        st.rerun()
    if qa3.button("Take an Exam", use_container_width=True):
        st.session_state["nav_page"] = "Tests & Exams"
        st.rerun()
    if qa4.button("Ask AI Tutor", use_container_width=True):
        st.session_state["nav_page"] = "AI English Tutor"
        st.rerun()
