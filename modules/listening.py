"""Module 4: Listening Practice with audio playback, replay, comprehension tests, and progress reports."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from config import BASE_DIR, LEVELS
from database import (
    get_listening_history,
    get_listening_lessons,
    save_listening_attempt,
    update_listening_audio_path,
)
from utils.scoring import calculate_percentage
from utils.speech_service import synthesize_speech


def _load_or_generate_audio(track: dict) -> tuple[bool, bytes | None, str, str]:
    """Return playable audio bytes from saved file or synthesize & cache via TTS."""
    audio_rel = (track.get("audio_path") or "").strip()
    if audio_rel:
        candidate = BASE_DIR / audio_rel
        if candidate.exists() and candidate.stat().st_size > 0:
            mime = "audio/wav" if candidate.suffix.lower() == ".wav" else "audio/mp3"
            return True, candidate.read_bytes(), mime, str(candidate)

    ok, audio_bytes, mime, path_or_err = synthesize_speech(track["transcript"], prefix=f"listen_{track['id']}")
    if ok and audio_bytes:
        try:
            rel = str(Path(path_or_err).relative_to(BASE_DIR))
            update_listening_audio_path(track["id"], rel)
        except Exception:
            pass
    return ok, audio_bytes, mime, path_or_err


def render_listening(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    show_tamil = bool(profile.get("tamil_support", 1))

    st.title("Listening Practice Studio")
    st.caption("Listen to English audio lessons and daily conversations, replay as needed, and test your comprehension.")

    tab_practice, tab_report = st.tabs(["Audio Lessons & Tests", "Listening Progress Report"])

    with tab_practice:
        f1, f2 = st.columns(2)
        level_filter = f1.selectbox("Filter by Level", ["All"] + LEVELS)
        cat_filter = f2.selectbox("Filter by Type", ["All", "Audio Lesson", "Daily Conversation"])

        tracks = get_listening_lessons(level_filter)
        if cat_filter != "All":
            tracks = [t for t in tracks if t["category"] == cat_filter]

        if not tracks:
            st.info("No listening lessons match this filter.")
            return

        selected_idx = st.selectbox(
            "Choose Audio Lesson",
            range(len(tracks)),
            format_func=lambda i: f"[{tracks[i]['level']} | {tracks[i]['category']}] {tracks[i]['title']}",
        )
        track = tracks[selected_idx]

        with st.container(border=True):
            st.subheader(track["title"])
            st.caption(f"Level: {track['level']}  |  Category: {track['category']}  |  Reward: Up to {track['xp_reward']} XP")

            ok, audio_bytes, mime, info = _load_or_generate_audio(track)
            if ok and audio_bytes:
                st.audio(audio_bytes, format=mime)
                st.caption("Use the audio player above to play, pause, or replay anytime before answering.")
            else:
                st.warning(f"Audio playback unavailable right now: {info}. You can read the transcript below.")

            reveal_transcript = st.checkbox("Show Transcript & Tamil Summary", key=f"rev_tr_{track['id']}")
            if reveal_transcript:
                st.write("**Transcript:**")
                st.write(track["transcript"])
                if show_tamil and track.get("tamil_summary"):
                    st.info(f"**Tamil Summary (தமிழ் சுருக்கம்):** {track['tamil_summary']}")

        with st.container(border=True):
            st.subheader("Listening Comprehension Quiz")
            questions = track.get("questions", [])
            if not questions:
                st.info("No comprehension questions configured for this audio track.")
            else:
                with st.form(key=f"listen_quiz_{track['id']}"):
                    answers = {}
                    for q_i, q in enumerate(questions):
                        st.write(f"**Q{q_i + 1}. {q['question']}**")
                        answers[q_i] = st.radio(
                            f"Answer Q{q_i + 1}",
                            q["options"],
                            index=None,
                            key=f"lq_{track['id']}_{q_i}",
                            label_visibility="collapsed",
                        )
                    submitted = st.form_submit_button("Submit Listening Answers", type="primary")

                if submitted:
                    missing = [i + 1 for i, a in answers.items() if a is None]
                    if missing:
                        st.warning(f"Please answer all questions (Missing: Q{', Q'.join(map(str, missing))}).")
                    else:
                        obtained = 0
                        total = len(questions)
                        for q_i, q in enumerate(questions):
                            chosen = answers[q_i]
                            expected = q["answer"]
                            if chosen == expected:
                                obtained += 1
                                st.success(f"Q{q_i + 1}: Correct! {q.get('explanation', '')}")
                            else:
                                st.error(f"Q{q_i + 1}: You chose '{chosen}'. Correct answer: '{expected}'. {q.get('explanation', '')}")

                        pct, badges = save_listening_attempt(
                            user_id=user_id,
                            listening_id=track["id"],
                            title=track["title"],
                            obtained_marks=float(obtained),
                            total_marks=float(total),
                            xp_reward=int(track["xp_reward"]),
                        )
                        st.metric("Your Listening Score", f"{obtained} / {total}", delta=f"{pct}%")
                        for b in badges:
                            st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")

    with tab_report:
        history = get_listening_history(user_id)
        all_tracks = get_listening_lessons()
        if not history:
            st.info("You haven't completed any listening comprehension tests yet.")
            return

        unique_done = len({h["listening_id"] for h in history})
        avg_pct = round(sum(h["percentage"] for h in history) / len(history), 2)
        best_pct = max(h["percentage"] for h in history)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Unique Tracks Completed", f"{unique_done} / {len(all_tracks)}")
        c2.metric("Total Attempts", len(history))
        c3.metric("Average Score", f"{avg_pct}%")
        c4.metric("Best Score", f"{best_pct}%")

        df = pd.DataFrame(
            [
                {
                    "Title": h["title"],
                    "Level": h["level"],
                    "Type": h["category"],
                    "Marks": f"{h['obtained_marks']}/{h['total_marks']}",
                    "Percentage": h["percentage"],
                    "Completed At": h["completed_at"],
                }
                for h in history
            ]
        )
        fig = px.bar(
            df.iloc[::-1],
            x="Title",
            y="Percentage",
            color="Level",
            title="Listening Comprehension Scores",
            color_discrete_sequence=["#5B4BDF", "#2563EB", "#7C3AED"],
        )
        fig.update_layout(yaxis_range=[0, 100], height=320)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
