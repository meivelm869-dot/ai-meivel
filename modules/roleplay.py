"""Module 11: AI Roleplay – realistic English conversation scenarios with post-session corrections."""

from __future__ import annotations

import time
import streamlit as st

from config import ROLEPLAY_SCENARIOS
from database import save_speaking_session
from utils.ai_service import is_ai_configured, roleplay_feedback, roleplay_reply
from utils.speech_service import synthesize_speech, transcribe_audio_bytes


def render_roleplay(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    level = profile.get("current_level", "Beginner")
    include_tamil = bool(profile.get("tamil_support", 1))

    st.title("AI Roleplay Scenarios")
    st.caption("Practice realistic English conversations and receive detailed grammar & phrasing feedback after every session.")

    if not is_ai_configured():
        st.warning("Configure `GEMINI_API_KEY` in `.env` to run live AI roleplay conversations.")

    sel_idx = st.selectbox(
        "Choose Conversation Scenario",
        range(len(ROLEPLAY_SCENARIOS)),
        format_func=lambda i: f"{ROLEPLAY_SCENARIOS[i]['title']} ({ROLEPLAY_SCENARIOS[i]['partner_role']})",
    )
    scenario = ROLEPLAY_SCENARIOS[sel_idx]

    with st.container(border=True):
        c1, c2 = st.columns([3, 1])
        c1.write(f"**Partner Role:** {scenario['partner_role']}")
        c1.write(scenario["description"])
        if c2.button("Start / Restart Scenario", use_container_width=True):
            st.session_state["active_roleplay"] = {
                "key": scenario["key"],
                "title": scenario["title"],
                "partner_role": scenario["partner_role"],
                "start_ts": time.time(),
                "messages": [{"role": "assistant", "content": scenario["starter"]}],
                "feedback": None,
            }
            st.rerun()

    rp = st.session_state.get("active_roleplay")
    if not rp or rp["key"] != scenario["key"]:
        st.session_state["active_roleplay"] = {
            "key": scenario["key"],
            "title": scenario["title"],
            "partner_role": scenario["partner_role"],
            "start_ts": time.time(),
            "messages": [{"role": "assistant", "content": scenario["starter"]}],
            "feedback": None,
        }
        rp = st.session_state["active_roleplay"]

    # Chat transcript
    for idx, msg in enumerate(rp["messages"]):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg["role"] == "assistant" and idx == len(rp["messages"]) - 1:
                if st.button("Listen to Partner", key=f"rp_tts_{rp['key']}_{idx}"):
                    ok_a, b_a, m_a, info_a = synthesize_speech(msg["content"], prefix=f"rp_{rp['key']}_{idx}")
                    if ok_a and b_a:
                        st.audio(b_a, format=m_a)
                    else:
                        st.warning(info_a)

    # Optional Voice Turn
    with st.expander("Speak Your Reply Using Microphone (Optional)"):
        mic_audio = st.audio_input("Record your roleplay response", key=f"rp_mic_{rp['key']}")
        if mic_audio and st.button("Use Voice Recording as Next Turn", key=f"rp_voice_send_{rp['key']}"):
            ok_s, stt_txt, stt_note = transcribe_audio_bytes(mic_audio.getvalue())
            st.caption(stt_note)
            if ok_s and stt_txt:
                rp["messages"].append({"role": "user", "content": stt_txt})
                with st.spinner(f"{rp['partner_role']} is responding..."):
                    ok_ai, reply = roleplay_reply(
                        rp["title"], rp["partner_role"], level, rp["messages"][:-1], stt_txt
                    )
                if ok_ai:
                    rp["messages"].append({"role": "assistant", "content": reply})
                    st.rerun()
                else:
                    st.error(reply)
            else:
                st.warning(stt_note)

    typed = st.chat_input(f"Reply to {rp['partner_role']}...")
    if typed:
        rp["messages"].append({"role": "user", "content": typed})
        with st.spinner(f"{rp['partner_role']} is replying..."):
            ok_ai, reply = roleplay_reply(
                rp["title"], rp["partner_role"], level, rp["messages"][:-1], typed
            )
        if ok_ai:
            rp["messages"].append({"role": "assistant", "content": reply})
            st.rerun()
        else:
            st.error(reply)

    st.divider()
    user_turns = [m for m in rp["messages"] if m["role"] == "user"]
    if st.button("End Session & Get Corrections", type="primary", disabled=len(user_turns) == 0):
        with st.spinner("Generating detailed grammar and phrasing feedback..."):
            ok_fb, fb_text = roleplay_feedback(rp["title"], level, rp["messages"], include_tamil=include_tamil)
        if not ok_fb:
            st.error(fb_text)
        else:
            rp["feedback"] = fb_text
            dur_mins = max(1.0, round((time.time() - rp["start_ts"]) / 60.0, 2))
            full_tx = "\n".join(f"{m['role']}: {m['content']}" for m in rp["messages"])
            _, badges = save_speaking_session(
                user_id=user_id,
                session_type="roleplay",
                topic=rp["title"],
                transcript=full_tx,
                duration_minutes=dur_mins,
                feedback=fb_text,
            )
            st.success(f"Roleplay session saved ({dur_mins} mins)!")
            for b in badges:
                st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")

    if rp.get("feedback"):
        with st.container(border=True):
            st.subheader("Post-Session Corrections & Coaching")
            st.write(rp["feedback"])
