"""Module 9: AI Video Communication with playback, comprehension quiz, AI dialogue scripts, and roleplay."""

from __future__ import annotations

from pathlib import Path
import streamlit as st

from config import BASE_DIR, LEVELS
from database import award_xp_and_update_streak, get_video_lessons
from utils.ai_service import generate_video_dialogue_script, is_ai_configured, roleplay_reply
from utils.scoring import calculate_percentage
from utils.speech_service import synthesize_speech

VIDEO_CATEGORIES = [
    "All",
    "English Learning Video Lessons",
    "Daily Conversation Videos",
    "Interview Communication Videos",
    "Presentation Practice Videos",
    "Professional Communication Videos",
]


def render_video_lessons(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    level = profile.get("current_level", "Beginner")

    st.title("AI Video Communication Lab")
    st.caption("Watch communication video lessons, test your comprehension, generate AI dialogue scripts, and practice live roleplay.")

    f1, f2 = st.columns(2)
    cat_filter = f1.selectbox("Video Category", VIDEO_CATEGORIES)
    lvl_filter = f2.selectbox("Level Filter", ["All"] + LEVELS)

    videos = get_video_lessons(category=cat_filter, level=lvl_filter)
    if not videos:
        st.info("No video lessons match this filter. Admins can add new videos from the Admin Dashboard.")
        return

    sel_idx = st.selectbox(
        "Choose Video Lesson",
        range(len(videos)),
        format_func=lambda i: f"[{videos[i]['level']} | {videos[i]['category']}] {videos[i]['title']}",
    )
    video = videos[sel_idx]

    with st.container(border=True):
        st.subheader(video["title"])
        st.caption(f"{video['category']}  |  Level: {video['level']}")
        st.write(video["description"])

        src = (video.get("video_source") or "").strip()
        local_candidate = BASE_DIR / src if src and not src.startswith(("http://", "https://")) else None
        if local_candidate and local_candidate.exists():
            st.video(str(local_candidate))
        elif src.startswith(("http://", "https://")):
            st.video(src)
        else:
            st.warning("Video source path is unavailable. Use the transcript and AI dialogue tools below.")

        with st.expander("Video Key Transcript & Notes"):
            st.write(video["transcript"])

    tab_quiz, tab_script, tab_rp = st.tabs(
        ["Video Comprehension Quiz", "AI Dialogue Script", "Video-Based AI Roleplay"]
    )

    with tab_quiz:
        questions = video.get("questions", [])
        if not questions:
            st.info("No comprehension questions added for this video yet.")
        else:
            with st.form(key=f"video_quiz_{video['id']}"):
                ans = {}
                for i, q in enumerate(questions):
                    st.write(f"**Q{i + 1}. {q['question']}**")
                    ans[i] = st.radio(
                        f"Video Q{i + 1}",
                        q["options"],
                        index=None,
                        key=f"vq_{video['id']}_{i}",
                        label_visibility="collapsed",
                    )
                sub = st.form_submit_button("Check Video Comprehension", type="primary")
            if sub:
                if any(v is None for v in ans.values()):
                    st.warning("Please answer all questions before submitting.")
                else:
                    correct = 0
                    for i, q in enumerate(questions):
                        if ans[i] == q["answer"]:
                            correct += 1
                            st.success(f"Q{i + 1}: Correct! {q.get('explanation', '')}")
                        else:
                            st.error(f"Q{i + 1}: Correct answer is '{q['answer']}'. {q.get('explanation', '')}")
                    pct = calculate_percentage(correct, len(questions))
                    xp = max(15, int(round(35 * (pct / 100.0))))
                    badges = award_xp_and_update_streak(user_id, "video", xp, f"Video quiz: {video['title']} ({pct}%)")
                    st.metric("Score", f"{correct}/{len(questions)}", delta=f"{pct}% (+{xp} XP)")
                    for b in badges:
                        st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")

    with tab_script:
        if not is_ai_configured():
            st.warning("Configure `GEMINI_API_KEY` in `.env` to generate AI dialogue scripts.")
        if st.button("Generate Practice Dialogue Script with AI", type="primary", key=f"gen_script_{video['id']}"):
            with st.spinner("Creating dialogue script from video lesson..."):
                ok, script_text = generate_video_dialogue_script(video["title"], video["level"], video["transcript"])
            if ok:
                st.session_state[f"video_script_{video['id']}"] = script_text
            else:
                st.error(script_text)

        saved_script = st.session_state.get(f"video_script_{video['id']}")
        if saved_script:
            st.write(saved_script)
            if st.button("Listen to Dialogue Script (TTS)", key=f"tts_vscript_{video['id']}"):
                ok_a, b_a, m_a, info_a = synthesize_speech(saved_script[:900], prefix=f"vscript_{video['id']}")
                if ok_a and b_a:
                    st.audio(b_a, format=m_a)
                else:
                    st.warning(info_a)

    with tab_rp:
        st.write(f"Practice a live conversation inspired by **{video['title']}**.")
        rp_key = f"video_rp_{video['id']}"
        if rp_key not in st.session_state:
            st.session_state[rp_key] = [
                {
                    "role": "assistant",
                    "content": f"Hi! Let's practice the scenario from '{video['title']}'. Go ahead and start the conversation, or ask me a question!",
                }
            ]

        for msg in st.session_state[rp_key]:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

        user_msg = st.text_input("Your line in the video roleplay", key=f"vrp_input_{video['id']}")
        c_send, c_reset = st.columns(2)
        if c_send.button("Send Line", type="primary", key=f"vrp_send_{video['id']}"):
            if not user_msg.strip():
                st.warning("Please type a response.")
            else:
                st.session_state[rp_key].append({"role": "user", "content": user_msg.strip()})
                ok_r, reply = roleplay_reply(
                    scenario_title=video["title"],
                    partner_role="Communication Practice Partner",
                    student_level=level,
                    history=st.session_state[rp_key][:-1],
                    user_message=user_msg.strip(),
                )
                if ok_r:
                    st.session_state[rp_key].append({"role": "assistant", "content": reply})
                    st.rerun()
                else:
                    st.error(reply)
        if c_reset.button("Reset Video Roleplay", key=f"vrp_reset_{video['id']}"):
            del st.session_state[rp_key]
            st.rerun()
