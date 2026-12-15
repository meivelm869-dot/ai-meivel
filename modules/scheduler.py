"""Module 10: Speaking Practice Scheduler with Morning/Afternoon/Evening slots and session timer."""

from __future__ import annotations

from datetime import date, datetime, time as dt_time
import time
import pandas as pd
import streamlit as st

from database import get_speaking_sessions, save_speaking_session, update_scheduled_session_status
from utils.scoring import calculate_percentage

SLOT_OPTIONS = {
    "Morning": ["06:30 AM", "07:30 AM", "08:30 AM", "09:30 AM", "10:30 AM"],
    "Afternoon": ["12:30 PM", "02:00 PM", "03:30 PM", "04:30 PM"],
    "Evening": ["05:30 PM", "06:30 PM", "07:30 PM", "08:30 PM", "09:15 PM"],
}

SPEAKING_TOPICS = [
    "Self Introduction & Career Goals",
    "Daily Routine Storytelling",
    "Job Interview Mock Q&A",
    "Workplace Status Update",
    "Describing a Book or Movie",
    "Group Discussion Argument Practice",
    "Customer Service & Polite Requests",
    "Public Speaking 2-Minute Pitch",
]


def render_scheduler(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    daily_goal_mins = max(5, int(profile.get("daily_goal_minutes", 20)))

    st.title("Speaking Practice Scheduler")
    st.caption("Schedule daily speaking slots, run timed speaking practice sessions, and meet your daily speaking minutes goal.")

    all_sessions = get_speaking_sessions(user_id)
    today_str = date.today().isoformat()
    today_mins = round(
        sum(s["duration_minutes"] for s in all_sessions if s["status"] == "completed" and s["created_at"][:10] == today_str),
        1,
    )
    goal_pct = calculate_percentage(today_mins, daily_goal_mins)

    g1, g2, g3 = st.columns(3)
    g1.metric("Today's Speaking Time", f"{today_mins} mins")
    g2.metric("Daily Speaking Goal", f"{daily_goal_mins} mins")
    g3.metric("Goal Progress", f"{goal_pct}%")
    st.progress(min(1.0, goal_pct / 100.0), text=f"Daily Speaking Goal: {today_mins} / {daily_goal_mins} minutes")

    st.divider()
    col_sched, col_timer = st.columns(2)

    with col_sched:
        with st.container(border=True):
            st.subheader("Book a Practice Slot")
            slot_period = st.radio("Time Slot Period", list(SLOT_OPTIONS.keys()), horizontal=True)
            with st.form("schedule_speaking_form"):
                sel_date = st.date_input("Select Date", value=date.today(), min_value=date.today())
                sel_time = st.selectbox("Select Time", SLOT_OPTIONS[slot_period])
                topic = st.selectbox("Choose Speaking Topic", SPEAKING_TOPICS)
                custom_topic = st.text_input("Or Enter Custom Topic (optional)")
                book_btn = st.form_submit_button("Schedule Speaking Slot", type="primary")

            if book_btn:
                final_topic = custom_topic.strip() or topic
                save_speaking_session(
                    user_id=user_id,
                    session_type="scheduled",
                    topic=final_topic,
                    duration_minutes=0.0,
                    slot_period=slot_period,
                    scheduled_date=sel_date.isoformat(),
                    scheduled_time=sel_time,
                    status="scheduled",
                )
                st.success(f"Scheduled '{final_topic}' for {sel_date.isoformat()} at {sel_time} ({slot_period}).")
                st.rerun()

    with col_timer:
        with st.container(border=True):
            st.subheader("Live Practice Session Timer")
            scheduled = [s for s in all_sessions if s["session_type"] == "scheduled" and s["status"] in ("scheduled", "in_progress")]
            if not scheduled:
                st.info("Schedule a speaking slot on the left to start your timed practice session.")
            else:
                sel_s_idx = st.selectbox(
                    "Select Scheduled Session",
                    range(len(scheduled)),
                    format_func=lambda i: f"[{scheduled[i]['scheduled_date']} {scheduled[i]['scheduled_time']}] {scheduled[i]['topic']}",
                )
                chosen = scheduled[sel_s_idx]
                active_timer = st.session_state.get("active_sched_timer")

                if not active_timer or active_timer.get("session_id") != chosen["id"]:
                    if st.button("Start Speaking Session", type="primary", use_container_width=True):
                        st.session_state["active_sched_timer"] = {
                            "session_id": chosen["id"],
                            "topic": chosen["topic"],
                            "start_ts": time.time(),
                        }
                        update_scheduled_session_status(chosen["id"], "in_progress")
                        st.rerun()
                else:
                    elapsed_sec = int(time.time() - active_timer["start_ts"])
                    mins_el, secs_el = divmod(elapsed_sec, 60)
                    st.metric("Session Elapsed Time", f"{mins_el:02d}:{secs_el:02d}")
                    st.write(f"**Practicing Topic:** {active_timer['topic']}")

                    notes = st.text_area("Self-reflection / key phrases practiced", key="sched_notes")
                    if st.button("Complete & Log Session", type="primary", use_container_width=True):
                        actual_mins = max(1.0, round(elapsed_sec / 60.0, 2))
                        badges = update_scheduled_session_status(
                            session_id=active_timer["session_id"],
                            status="completed",
                            duration_minutes=actual_mins,
                            feedback=notes.strip() or "Completed scheduled speaking practice.",
                        )
                        del st.session_state["active_sched_timer"]
                        st.success(f"Session completed and logged ({actual_mins} minutes)!")
                        for b in badges:
                            st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")
                        st.rerun()

    st.subheader("Scheduled & Completed Speaking History")
    sched_history = [s for s in all_sessions if s["session_type"] == "scheduled"]
    if not sched_history:
        st.info("No scheduled speaking slots yet.")
    else:
        df = pd.DataFrame(
            [
                {
                    "Date": s["scheduled_date"],
                    "Period": s["slot_period"],
                    "Time": s["scheduled_time"],
                    "Topic": s["topic"],
                    "Status": s["status"].title(),
                    "Minutes": s["duration_minutes"],
                    "Notes": s["feedback"],
                }
                for s in sched_history
            ]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
