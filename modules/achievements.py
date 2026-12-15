"""Module 12: Achievements, XP Ranks, Leaderboard, and Course Completion Certificates."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config import BADGE_DEFINITIONS, LEVELS
from database import get_leaderboard, get_or_issue_certificate, get_student_dashboard_data, get_user_certificates
from utils.certificates import generate_certificate_pdf, generate_certificate_png


def render_achievements(user_session: dict) -> None:
    user_id = user_session["user_id"]
    dash = get_student_dashboard_data(user_id)
    user = dash["user"]

    st.title("Achievements, Rewards & Certificates")
    st.caption("Earn real XP points, maintain daily streaks, unlock verified badges, climb the leaderboard, and download course completion certificates.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total XP", f"{dash['total_xp']:,}")
    c2.metric("XP Rank", dash["xp_tier"])
    c3.metric("Learning Streak", f"{dash['profile'].get('streak_days', 0)} days")
    c4.metric("Badges Unlocked", f"{len(dash['badges'])} / {len(BADGE_DEFINITIONS)}")

    tab_badges, tab_board, tab_certs = st.tabs(["Achievement Badges", "Student Leaderboard", "Course Certificates"])

    with tab_badges:
        earned_map = {b["badge_code"]: b for b in dash["badges"]}
        cols = st.columns(2)
        for idx, badge in enumerate(BADGE_DEFINITIONS):
            col = cols[idx % 2]
            with col:
                with st.container(border=True):
                    unlocked = earned_map.get(badge["code"])
                    if unlocked:
                        st.success(f"{badge['icon']} **{badge['name']}** — UNLOCKED")
                        st.write(badge["description"])
                        st.caption(f"Earned on: {unlocked['earned_at']}")
                    else:
                        st.write(f"🔒 **{badge['name']}** — Locked")
                        st.caption(badge["description"])

    with tab_board:
        st.subheader("Top Learners Leaderboard")
        board = get_leaderboard(25)
        if not board:
            st.info("No active students on the leaderboard yet.")
        else:
            df = pd.DataFrame(
                [
                    {
                        "Rank": i + 1,
                        "Student": r["full_name"],
                        "Username": f"@{r['username']}",
                        "Level": r["current_level"],
                        "XP": r["total_xp"],
                        "Lessons": r["lessons_done"],
                        "Avg Score %": r["avg_score"],
                        "Streak (days)": r["streak_days"],
                    }
                    for i, r in enumerate(board)
                ]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)

    with tab_certs:
        st.subheader("Course Completion Certificates")
        st.info(
            "Certificate Requirement: Complete **100% of lessons** in a level AND score **60% or higher** in that level's Final Level Examination (or level test)."
        )
        for lvl in LEVELS:
            cert = get_or_issue_certificate(user_id, lvl)
            with st.container(border=True):
                c_info, c_dl = st.columns([2, 1])
                with c_info:
                    st.subheader(f"{lvl} Level Certificate")
                    if cert:
                        st.success(f"Earned! Certificate ID: `{cert['certificate_code']}` (Issued {cert['issued_at'][:10]})")
                    else:
                        st.write("Not yet unlocked. Complete all lessons and pass the level examination to earn this certificate.")
                with c_dl:
                    if cert:
                        png_bytes = generate_certificate_png(
                            user["full_name"], lvl, cert["certificate_code"], cert["issued_at"]
                        )
                        pdf_bytes = generate_certificate_pdf(
                            user["full_name"], lvl, cert["certificate_code"], cert["issued_at"]
                        )
                        st.download_button(
                            "Download PNG",
                            data=png_bytes,
                            file_name=f"SpeakPro_{lvl}_Certificate.png",
                            mime="image/png",
                            use_container_width=True,
                        )
                        st.download_button(
                            "Download PDF",
                            data=pdf_bytes,
                            file_name=f"SpeakPro_{lvl}_Certificate.pdf",
                            mime="application/pdf",
                            use_container_width=True,
                        )
