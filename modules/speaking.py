"""Module 8: Voice and Speaking Practice with microphone recording, STT, TTS, and AI evaluation."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from database import get_speaking_sessions, save_speaking_session
from utils.ai_service import evaluate_speaking_transcript, is_ai_configured, roleplay_reply
from utils.speech_service import (
    analyze_wav_audio,
    compare_read_aloud,
    synthesize_speech,
    transcribe_audio_bytes,
)

PRONUNCIATION_WORDS = [
    ("Pronunciation", "pro-NUN-see-AY-shun", "Clear pronunciation helps listeners understand you effortlessly."),
    ("Comfortable", "KUMF-ter-bul", "Please make yourself comfortable before the interview begins."),
    ("Entrepreneur", "on-truh-pruh-NUR", "Every entrepreneur learns from customer feedback."),
    ("Schedule", "SKED-yool / SHED-yool", "Let us check tomorrow's schedule before booking the room."),
    ("Opportunity", "op-er-TOO-nuh-tee", "This internship is a great opportunity to build communication skills."),
]

DAILY_TOPICS = [
    "Introduce yourself and share one personal goal for this month.",
    "Describe your favorite meal and why you enjoy it.",
    "Talk about a challenge you overcame recently in college or work.",
    "Explain why learning English communication matters for your career.",
    "Describe your hometown to someone visiting for the first time.",
]

READ_ALOUD_PASSAGES = [
    "Good morning everyone! Today I am going to share three practical ways to improve daily English fluency through active listening and speaking.",
    "Thank you for calling SpeakPro Academy. Our morning support desk is available from nine AM to one PM, Monday through Saturday.",
    "Consistent small steps every day produce remarkable confidence over time, especially when you speak aloud without fearing mistakes.",
]


def _render_voice_input_block(key_prefix: str) -> tuple[bytes | None, dict]:
    """Capture audio via native st.audio_input or uploaded WAV and compute real WAV acoustic metrics."""
    recorded = st.audio_input("Record your voice with microphone", key=f"{key_prefix}_mic")
    uploaded = st.file_uploader("Or upload a WAV audio file", type=["wav"], key=f"{key_prefix}_up")

    audio_bytes = None
    if recorded is not None:
        audio_bytes = recorded.getvalue()
    elif uploaded is not None:
        audio_bytes = uploaded.getvalue()

    stats = {}
    if audio_bytes:
        st.audio(audio_bytes, format="audio/wav")
        stats = analyze_wav_audio(audio_bytes)
        if stats.get("valid"):
            a1, a2, a3 = st.columns(3)
            a1.metric("Duration", f"{stats['duration_seconds']} s")
            a2.metric("Sample Rate", f"{stats['sample_rate']} Hz")
            a3.metric("Audio Level (RMS)", f"{stats['rms_level']}")
            if stats.get("is_too_short"):
                st.warning("Recording is shorter than 0.8 seconds—try speaking a complete sentence.")
            if stats.get("is_too_quiet"):
                st.warning("Microphone input sounds very quiet. Move closer to your mic for clearer recognition.")
    return audio_bytes, stats


def render_speaking(user_session: dict) -> None:
    user_id = user_session["user_id"]
    profile = user_session.get("profile", {})
    level = profile.get("current_level", "Beginner")
    include_tamil = bool(profile.get("tamil_support", 1))

    st.title("Voice & Speaking Practice")
    st.caption(
        "Record your voice, listen to model pronunciation, practice read-alouds, and receive AI coaching on fluency, grammar, vocabulary, pronunciation, and sentence formation."
    )
    st.info(
        "Transparency Note: Automated Speech-to-Text (STT) is a helpful practice aid, not a human ear. "
        "It may occasionally mishear regional accents, fast speech, or background noise—you can always review and edit the recognized transcript before AI evaluation."
    )

    tab_pron, tab_topic, tab_read, tab_chat, tab_hist = st.tabs(
        ["Pronunciation Practice", "Daily Speaking Topics", "Read Aloud", "Voice Conversation with AI", "Session History"]
    )

    # 1. Pronunciation Practice
    with tab_pron:
        word_idx = st.selectbox(
            "Select a word to practice",
            range(len(PRONUNCIATION_WORDS)),
            format_func=lambda i: f"{PRONUNCIATION_WORDS[i][0]}  ({PRONUNCIATION_WORDS[i][1]})",
        )
        word, phonetic, sample_sent = PRONUNCIATION_WORDS[word_idx]
        with st.container(border=True):
            st.subheader(f"{word}  —  /{phonetic}/")
            st.write(f"**Practice Sentence:** {sample_sent}")
            if st.button("Play Model Pronunciation (TTS)", key="play_pron_model"):
                ok_a, b_a, mime_a, info_a = synthesize_speech(f"{word}. {sample_sent}", prefix=f"pron_{word.lower()}")
                if ok_a and b_a:
                    st.audio(b_a, format=mime_a)
                else:
                    st.warning(info_a)

        audio_bytes, stats = _render_voice_input_block("pron")
        if audio_bytes and st.button("Recognize & Evaluate Pronunciation Practice", type="primary", key="eval_pron"):
            ok_stt, stt_text, stt_note = transcribe_audio_bytes(audio_bytes)
            st.caption(stt_note)
            if ok_stt:
                st.write(f"**Recognized Speech:** {stt_text}")
                cmp_res = compare_read_aloud(sample_sent, stt_text)
                st.metric("Estimated Word Match (STT)", f"{cmp_res['match_percent']}%")
                if cmp_res["missed_words"]:
                    st.caption(f"Words not clearly matched by STT: {', '.join(cmp_res['missed_words'])}")
                dur_mins = max(0.5, round(stats.get("duration_seconds", 15) / 60.0, 2))
                _, badges = save_speaking_session(
                    user_id=user_id,
                    session_type="pronunciation",
                    topic=f"Pronunciation: {word}",
                    transcript=stt_text,
                    duration_minutes=dur_mins,
                    pronunciation_score=round(cmp_res["match_percent"] / 10.0, 1),
                    feedback=f"STT word match: {cmp_res['match_percent']}% (approximate).",
                )
                st.success("Pronunciation practice saved!")
                for b in badges:
                    st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")
            else:
                st.warning(stt_note)

    # 2. Daily Speaking Topics
    with tab_topic:
        topic = st.selectbox("Choose Daily Speaking Topic", DAILY_TOPICS)
        if st.button("Listen to Topic Prompt", key="tts_topic"):
            ok_a, b_a, mime_a, info_a = synthesize_speech(topic, prefix="daily_topic")
            if ok_a and b_a:
                st.audio(b_a, format=mime_a)
            else:
                st.warning(info_a)

        audio_bytes, stats = _render_voice_input_block("topic")
        if audio_bytes and st.button("Transcribe My Recording", key="stt_topic"):
            ok_stt, stt_text, stt_note = transcribe_audio_bytes(audio_bytes)
            st.caption(stt_note)
            if ok_stt:
                st.session_state["topic_transcript_box"] = stt_text
            else:
                st.warning(stt_note)

        transcript_text = st.text_area(
            "Spoken Transcript (auto-filled by voice recognition or type/correct any misheard words)",
            key="topic_transcript_box",
            height=130,
            placeholder="Record your voice above and click 'Transcribe My Recording', or type your spoken answer...",
        )

        if st.button("Evaluate Speaking with AI Coach", type="primary", key="ai_eval_topic"):
            if len(transcript_text.strip()) < 10:
                st.warning("Please speak or enter at least a couple of sentences (10+ characters) before evaluating.")
            elif not is_ai_configured():
                st.error("Google Gemini API key is required for AI speaking evaluation. Configure GEMINI_API_KEY in .env.")
            else:
                with st.spinner("Evaluating fluency, grammar, vocabulary, pronunciation cues, and sentence formation..."):
                    ok_e, ev, msg_e = evaluate_speaking_transcript(
                        topic=topic,
                        transcript=transcript_text,
                        student_level=level,
                        include_tamil=include_tamil,
                    )
                if not ok_e or not ev:
                    st.error(msg_e)
                else:
                    s1, s2, s3, s4, s5 = st.columns(5)
                    s1.metric("Fluency", f"{ev['fluency_score']}/10")
                    s2.metric("Grammar", f"{ev['grammar_score']}/10")
                    s3.metric("Vocabulary", f"{ev['vocabulary_score']}/10")
                    s4.metric("Pronunciation", f"{ev['pronunciation_score']}/10")
                    s5.metric("Sentence Form", f"{ev['sentence_formation_score']}/10")

                    with st.container(border=True):
                        st.write("**Strengths:**")
                        for st_pt in ev.get("strengths", []):
                            st.write(f"- {st_pt}")
                        st.write("**Corrections:**")
                        for c_pt in ev.get("corrections", []):
                            st.write(f"- {c_pt}")
                        st.write("**Improved Natural Version:**")
                        st.info(ev.get("improved_response", ""))
                        st.write("**Coaching Suggestion:**", ev.get("suggestions", ""))
                        if include_tamil and ev.get("tamil_tip"):
                            st.caption(f"தமிழ் குறிப்பு: {ev['tamil_tip']}")

                    dur_mins = max(1.0, round(stats.get("duration_seconds", 60) / 60.0, 2))
                    fb_summary = f"{ev.get('suggestions', '')} | Improved: {ev.get('improved_response', '')}"
                    _, badges = save_speaking_session(
                        user_id=user_id,
                        session_type="daily_topic",
                        topic=topic,
                        transcript=transcript_text,
                        duration_minutes=dur_mins,
                        fluency_score=ev["fluency_score"],
                        grammar_score=ev["grammar_score"],
                        vocabulary_score=ev["vocabulary_score"],
                        pronunciation_score=ev["pronunciation_score"],
                        sentence_score=ev["sentence_formation_score"],
                        feedback=fb_summary,
                    )
                    st.success("Speaking evaluation saved to your progress!")
                    for b in badges:
                        st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")

    # 3. Read Aloud Exercises
    with tab_read:
        p_idx = st.selectbox(
            "Select Read-Aloud Passage",
            range(len(READ_ALOUD_PASSAGES)),
            format_func=lambda i: f"Passage {i + 1}: {READ_ALOUD_PASSAGES[i][:55]}...",
        )
        target_passage = READ_ALOUD_PASSAGES[p_idx]
        with st.container(border=True):
            st.write("**Read this passage aloud clearly:**")
            st.write(target_passage)
            if st.button("Hear Model Reading (TTS)", key="tts_read_aloud"):
                ok_a, b_a, mime_a, info_a = synthesize_speech(target_passage, prefix=f"read_aloud_{p_idx}")
                if ok_a and b_a:
                    st.audio(b_a, format=mime_a)
                else:
                    st.warning(info_a)

        audio_bytes_ra, stats_ra = _render_voice_input_block("read_aloud")
        if audio_bytes_ra and st.button("Check My Read-Aloud", type="primary", key="check_ra"):
            ok_stt, stt_text, stt_note = transcribe_audio_bytes(audio_bytes_ra)
            st.caption(stt_note)
            if ok_stt:
                st.write(f"**Recognized Transcript:** {stt_text}")
                cmp = compare_read_aloud(target_passage, stt_text)
                c1, c2, c3 = st.columns(3)
                c1.metric("Approximate Word Match", f"{cmp['match_percent']}%")
                c2.metric("Target Words", cmp["target_word_count"])
                c3.metric("Recognized Words", cmp["spoken_word_count"])
                if cmp["missed_words"]:
                    st.warning(
                        f"Words that STT missed or heard differently: {', '.join(cmp['missed_words'])}. "
                        "(Remember: STT is imperfect, so focus on clear pacing and consonant endings.)"
                    )
                dur_mins = max(0.5, round(stats_ra.get("duration_seconds", 30) / 60.0, 2))
                _, badges = save_speaking_session(
                    user_id=user_id,
                    session_type="read_aloud",
                    topic=f"Read Aloud #{p_idx + 1}",
                    transcript=stt_text,
                    duration_minutes=dur_mins,
                    pronunciation_score=round(cmp["match_percent"] / 10.0, 1),
                    feedback=f"Approximate STT match: {cmp['match_percent']}%",
                )
                for b in badges:
                    st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")
            else:
                st.warning(stt_note)

    # 4. Voice Conversation with AI
    with tab_chat:
        st.write("Have a spoken English conversation with SpeakPro AI. Record your voice (or type) and listen to the AI's spoken reply.")
        if "voice_chat_history" not in st.session_state:
            st.session_state["voice_chat_history"] = [
                {"role": "assistant", "content": "Hello! I'm your AI speaking partner. Tell me about your day or anything you'd like to practice talking about!"}
            ]

        for idx, msg in enumerate(st.session_state["voice_chat_history"]):
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
                if msg["role"] == "assistant" and idx == len(st.session_state["voice_chat_history"]) - 1:
                    ok_tts, b_tts, m_tts, _ = synthesize_speech(msg["content"], prefix=f"vchat_{idx}")
                    if ok_tts and b_tts:
                        st.audio(b_tts, format=m_tts)

        vc_audio = st.audio_input("Speak your reply", key="voice_chat_mic")
        typed_reply = st.text_input("Or type/edit your spoken reply here", key="voice_chat_typed")

        col_send, col_save = st.columns(2)
        if col_send.button("Send Voice / Text Reply", type="primary"):
            user_text = typed_reply.strip()
            if not user_text and vc_audio is not None:
                ok_s, s_txt, s_note = transcribe_audio_bytes(vc_audio.getvalue())
                st.caption(s_note)
                if ok_s:
                    user_text = s_txt
                else:
                    st.warning(s_note)
            if user_text:
                st.session_state["voice_chat_history"].append({"role": "user", "content": user_text})
                ok_ai, ai_reply = roleplay_reply(
                    scenario_title="Friendly Daily English Conversation",
                    partner_role="Supportive English Speaking Partner",
                    student_level=level,
                    history=st.session_state["voice_chat_history"][:-1],
                    user_message=user_text,
                )
                if ok_ai:
                    st.session_state["voice_chat_history"].append({"role": "assistant", "content": ai_reply})
                    st.rerun()
                else:
                    st.error(ai_reply)

        if col_save.button("Finish & Save Voice Conversation"):
            turns = [m for m in st.session_state["voice_chat_history"] if m["role"] == "user"]
            if not turns:
                st.warning("Say at least one turn before saving.")
            else:
                full_tx = "\n".join(m["content"] for m in turns)
                _, badges = save_speaking_session(
                    user_id=user_id,
                    session_type="voice_chat",
                    topic="Voice Conversation with AI",
                    transcript=full_tx,
                    duration_minutes=max(1.0, len(turns) * 0.8),
                    feedback=f"Completed {len(turns)} spoken conversation turns.",
                )
                st.success("Voice conversation saved to your speaking log!")
                for b in badges:
                    st.toast(f"Badge unlocked: {b['icon']} {b['name']}!")
                st.session_state["voice_chat_history"] = [
                    {"role": "assistant", "content": "Great session! Ready whenever you want to start another conversation."}
                ]

    # 5. History
    with tab_hist:
        sessions = get_speaking_sessions(user_id)
        if not sessions:
            st.info("No speaking practice sessions saved yet.")
            return
        df = pd.DataFrame(
            [
                {
                    "Type": s["session_type"],
                    "Topic": s["topic"],
                    "Duration (m)": s["duration_minutes"],
                    "Fluency": s["fluency_score"],
                    "Grammar": s["grammar_score"],
                    "Vocab": s["vocabulary_score"],
                    "Pronunciation": s["pronunciation_score"],
                    "Date": s["created_at"],
                }
                for s in sessions
            ]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
