"""SpeakPro AI – English Communication Academy (Main Streamlit Application)."""

from __future__ import annotations

import streamlit as st

from auth import get_or_create_default_student_session, update_student_profile
from config import APP_ICON, APP_NAME, APP_SHORT_NAME, APP_TAGLINE, LEVELS
from database import init_db
from modules.achievements import render_achievements
from modules.admin import render_admin
from modules.ai_assistant import render_ai_assistant
from modules.dashboard import render_dashboard
from modules.extras import render_extras
from modules.learning import render_learning
from modules.listening import render_listening
from modules.performance import render_performance
from modules.roleplay import render_roleplay
from modules.scheduler import render_scheduler
from modules.speaking import render_speaking
from modules.tests import render_tests
from modules.video_lessons import render_video_lessons

st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize SQLite schema and seed data on startup
init_db()


def _render_profile_page(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})

    st.title("Student Profile & Learning Preferences")
    st.caption("Personalize your name, English level, daily speaking & XP goals, and Tamil explanation preference.")

    with st.container(border=True):
        st.subheader("Profile Details")
        with st.form("profile_update_form"):
            p1, p2 = st.columns(2)
            full_name = p1.text_input("Full Name", value=user_session["full_name"])
            email = p2.text_input("Email Address", value=user_session["email"])

            p3, p4, p5 = st.columns(3)
            cur_lvl = profile.get("current_level", "Beginner")
            level = p3.selectbox("Current English Level", LEVELS, index=LEVELS.index(cur_lvl) if cur_lvl in LEVELS else 0)
            goal_mins = p4.number_input("Daily Speaking Goal (mins)", min_value=5, max_value=240, value=int(profile.get("daily_goal_minutes", 20)))
            goal_xp = p5.number_input("Daily XP Goal", min_value=20, max_value=1000, value=int(profile.get("daily_xp_goal", 100)))

            tamil_support = st.toggle("Enable Tamil Explanations (தமிழ் விளக்கம்)", value=bool(profile.get("tamil_support", 1)))
            bio = st.text_area("Learning Goals / Bio", value=profile.get("bio", ""), placeholder="Share why you are learning English...")
            save_prof = st.form_submit_button("Save Profile Changes", type="primary")

        if save_prof:
            ok, msg = update_student_profile(
                user_id=user_id,
                full_name=full_name,
                email=email,
                current_level=level,
                daily_goal_minutes=int(goal_mins),
                daily_xp_goal=int(goal_xp),
                tamil_support=tamil_support,
                bio=bio,
            )
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


def main() -> None:
    user_session = get_or_create_default_student_session()

    # Sidebar Navigation
    with st.sidebar:
        st.header(f"{APP_ICON} {APP_SHORT_NAME}")
        st.caption(APP_TAGLINE)
        st.divider()

        st.write(f"**{user_session['full_name']}**")
        st.caption(f"Level: {user_session['profile'].get('current_level', 'Beginner')}")

        nav_options = [
            "Dashboard",
            "English Learning",
            "Listening Practice",
            "Tests & Exams",
            "Performance Analytics",
            "AI English Tutor",
            "Voice & Speaking",
            "Video Communication",
            "Speaking Scheduler",
            "AI Roleplay",
            "Achievements & Certificates",
            "Communication Hub",
            "My Profile",
            "Admin Dashboard",
        ]

        default_nav = st.session_state.get("nav_page", "Dashboard")
        if default_nav not in nav_options:
            default_nav = "Dashboard"

        chosen_page = st.radio(
            "Navigation",
            nav_options,
            index=nav_options.index(default_nav),
        )
        st.session_state["nav_page"] = chosen_page

    # Route to selected module
    page = st.session_state.get("nav_page", "Dashboard")
    if page == "Dashboard":
        render_dashboard(user_session)
    elif page == "English Learning":
        render_learning(user_session)
    elif page == "Listening Practice":
        render_listening(user_session)
    elif page == "Tests & Exams":
        render_tests(user_session)
    elif page == "Performance Analytics":
        render_performance(user_session)
    elif page == "AI English Tutor":
        render_ai_assistant(user_session)
    elif page == "Voice & Speaking":
        render_speaking(user_session)
    elif page == "Video Communication":
        render_video_lessons(user_session)
    elif page == "Speaking Scheduler":
        render_scheduler(user_session)
    elif page == "AI Roleplay":
        render_roleplay(user_session)
    elif page == "Achievements & Certificates":
        render_achievements(user_session)
    elif page == "Communication Hub":
        render_extras(user_session)
    elif page == "My Profile":
        _render_profile_page(user_session)
    elif page == "Admin Dashboard":
        render_admin({**user_session, "role": "admin"})


if __name__ == "__main__":
    main()
