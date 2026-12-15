"""Text-to-Speech, Speech-to-Text, and WAV audio analysis services for SpeakPro AI."""

from __future__ import annotations

import difflib
import hashlib
import io
import re
import wave
from pathlib import Path
from typing import Any

import numpy as np
import speech_recognition as sr
from gtts import gTTS

from config import AUDIO_DIR


def synthesize_speech(text: str, prefix: str = "tts", lang: str = "en") -> tuple[bool, bytes | None, str, str]:
    """
    Convert English text to playable audio bytes, caching in data/audio/.
    Tries gTTS (.mp3) first and falls back to offline pyttsx3 (.wav) if offline.
    Returns: (success, audio_bytes, mime_format, file_path_or_error_message)
    """
    clean_text = (text or "").strip()
    if not clean_text:
        return False, None, "", "No text provided for audio playback."

    digest = hashlib.sha256(f"{lang}:{clean_text}".encode("utf-8")).hexdigest()[:16]
    mp3_path = AUDIO_DIR / f"{prefix}_{digest}.mp3"
    wav_path = AUDIO_DIR / f"{prefix}_{digest}.wav"

    if mp3_path.exists() and mp3_path.stat().st_size > 0:
        return True, mp3_path.read_bytes(), "audio/mp3", str(mp3_path)
    if wav_path.exists() and wav_path.stat().st_size > 0:
        return True, wav_path.read_bytes(), "audio/wav", str(wav_path)

    # Attempt 1: gTTS (online)
    try:
        tts = gTTS(text=clean_text, lang=lang, slow=False)
        tts.save(str(mp3_path))
        if mp3_path.exists() and mp3_path.stat().st_size > 0:
            return True, mp3_path.read_bytes(), "audio/mp3", str(mp3_path)
    except Exception:
        if mp3_path.exists():
            mp3_path.unlink(missing_ok=True)

    # Attempt 2: Offline pyttsx3 (Windows SAPI5)
    try:
        import pyttsx3

        try:
            import pythoncom

            pythoncom.CoInitialize()
        except Exception:
            pass

        engine = pyttsx3.init()
        engine.setProperty("rate", 160)
        engine.save_to_file(clean_text, str(wav_path))
        engine.runAndWait()
        engine.stop()
        if wav_path.exists() and wav_path.stat().st_size > 0:
            return True, wav_path.read_bytes(), "audio/wav", str(wav_path)
    except Exception as exc:
        if wav_path.exists():
            wav_path.unlink(missing_ok=True)
        return False, None, "", f"Audio synthesis failed (both gTTS and offline TTS): {exc}"

    return False, None, "", "Could not generate audio output."


def analyze_wav_audio(audio_bytes: bytes) -> dict[str, Any]:
    """Compute real acoustic metrics from recorded WAV bytes using wave + numpy."""
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            n_channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            framerate = wf.getframerate()
            n_frames = wf.getnframes()
            raw_frames = wf.readframes(n_frames)

        duration_sec = round(n_frames / float(framerate), 2) if framerate > 0 else 0.0
        dtype = np.int16 if sampwidth == 2 else (np.int8 if sampwidth == 1 else np.int32)
        samples = np.frombuffer(raw_frames, dtype=dtype).astype(np.float32)
        if n_channels > 1 and len(samples) >= n_channels:
            samples = samples.reshape(-1, n_channels).mean(axis=1)

        max_val = float(np.iinfo(dtype).max)
        norm = samples / max_val if max_val > 0 else samples
        rms = float(np.sqrt(np.mean(np.square(norm)))) if len(norm) else 0.0
        peak = float(np.max(np.abs(norm))) if len(norm) else 0.0

        return {
            "valid": True,
            "duration_seconds": duration_sec,
            "sample_rate": framerate,
            "rms_level": round(rms, 4),
            "peak_amplitude": round(peak, 4),
            "is_too_quiet": rms < 0.008,
            "is_too_short": duration_sec < 0.8,
        }
    except Exception as exc:
        return {
            "valid": False,
            "duration_seconds": 0.0,
            "error": str(exc),
            "is_too_quiet": False,
            "is_too_short": False,
        }


def transcribe_audio_bytes(audio_bytes: bytes) -> tuple[bool, str, str]:
    """
    Transcribe WAV audio bytes using SpeechRecognition.
    Returns (success, transcript_or_empty, status_note).
    Never claims speech recognition is 100% accurate.
    """
    if not audio_bytes:
        return False, "", "No audio data received."

    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.2)
            audio_data = recognizer.record(source)
        transcript = recognizer.recognize_google(audio_data, language="en-IN")
        return (
            True,
            transcript.strip(),
            "Automated Speech-to-Text completed. Note: Speech recognition is an estimate and may mishear accents, background noise, or fast words.",
        )
    except sr.UnknownValueError:
        return (
            False,
            "",
            "Speech recognition could not clearly understand the audio. Please speak closer to the microphone in a quiet space, or type/edit your response below.",
        )
    except sr.RequestError as exc:
        return (
            False,
            "",
            f"Speech-to-Text service is unreachable ({exc}). Check your internet connection or type your spoken response manually below.",
        )
    except Exception as exc:
        return (
            False,
            "",
            f"Audio format could not be processed directly as WAV ({exc}). Please use the built-in microphone recorder or upload a standard PCM .wav file.",
        )


def compare_read_aloud(target_text: str, recognized_text: str) -> dict[str, Any]:
    """Compare recognized speech against a target read-aloud sentence honestly."""
    clean_target = re.sub(r"[^a-z0-9\s]", "", (target_text or "").lower()).split()
    clean_spoken = re.sub(r"[^a-z0-9\s]", "", (recognized_text or "").lower()).split()

    if not clean_target:
        return {"match_percent": 0.0, "matched_words": [], "missed_words": []}

    sm = difflib.SequenceMatcher(None, clean_target, clean_spoken)
    match_pct = round(sm.ratio() * 100.0, 1)

    spoken_set = set(clean_spoken)
    matched = [w for w in clean_target if w in spoken_set]
    missed = [w for w in clean_target if w not in spoken_set]
    return {
        "match_percent": match_pct,
        "matched_words": matched,
        "missed_words": missed,
        "target_word_count": len(clean_target),
        "spoken_word_count": len(clean_spoken),
    }
