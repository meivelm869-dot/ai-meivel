"""Central configuration and constants for SpeakPro AI."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

APP_NAME = "SpeakPro AI – English Communication Academy"
APP_SHORT_NAME = "SpeakPro AI"
APP_TAGLINE = "Learn English | Listen | Speak | Practice | Test | Achieve"
APP_ICON = "🎓"

DATA_DIR = BASE_DIR / "data"
LESSONS_DIR = DATA_DIR / "lessons"
AUDIO_DIR = DATA_DIR / "audio"
VIDEOS_DIR = DATA_DIR / "videos"

for _dir in (DATA_DIR, LESSONS_DIR, AUDIO_DIR, VIDEOS_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

_raw_db_path = os.getenv("SPEAKPRO_DB_PATH", "data/speakpro.db")
DB_PATH = Path(_raw_db_path)
if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
GEMINI_FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.5-flash",
    "gemini-4-hydrogen",
]

ADMIN_BOOTSTRAP_USERNAME = os.getenv("ADMIN_USERNAME", "admin").strip() or "admin"
ADMIN_BOOTSTRAP_EMAIL = os.getenv("ADMIN_EMAIL", "admin@speakpro.local").strip() or "admin@speakpro.local"
ADMIN_BOOTSTRAP_PASSWORD = os.getenv("ADMIN_INITIAL_PASSWORD", "Admin@123")

LEVELS = ["Beginner", "Intermediate", "Advanced"]

LEVEL_XP_THRESHOLDS = {
    "Beginner": 0,
    "Intermediate": 300,
    "Advanced": 800,
    "Expert": 1500,
}

EXAM_CATEGORIES = [
    "Grammar Test",
    "Vocabulary Test",
    "Listening Test",
    "Reading Test",
    "Sentence Formation Test",
    "Speaking Assessment",
    "Weekly Test",
    "Final Level Examination",
]

ROLEPLAY_SCENARIOS = [
    {
        "key": "job_interview",
        "title": "Job Interview",
        "partner_role": "HR & Technical Interviewer",
        "description": "Practice answering common interview questions professionally and confidently.",
        "starter": "Hello! Welcome to the interview. Thank you for joining us today. Could you please tell me a little about yourself and why you are interested in this role?",
    },
    {
        "key": "college_intro",
        "title": "College Introduction",
        "partner_role": "New Classmate & Orientation Coordinator",
        "description": "Introduce yourself to peers and faculty on your first day at college.",
        "starter": "Hi there! Welcome to orientation day. I'm Priya from the Computer Science department. What's your name, and which course are you joining?",
    },
    {
        "key": "classroom_conversation",
        "title": "Classroom Conversation",
        "partner_role": "English Lecturer",
        "description": "Ask doubts, participate in class discussions, and answer questions politely.",
        "starter": "Good morning! Before we start today's topic on effective communication, did everyone review yesterday's notes? Do you have any questions?",
    },
    {
        "key": "shopping_conversation",
        "title": "Shopping Conversation",
        "partner_role": "Store Sales Associate",
        "description": "Ask about sizes, prices, discounts, and return policies at a store.",
        "starter": "Good afternoon! Welcome to CityMart. Are you looking for anything specific today, or would you like to browse our new arrivals?",
    },
    {
        "key": "restaurant_conversation",
        "title": "Restaurant Conversation",
        "partner_role": "Restaurant Server",
        "description": "Book a table, order food, ask about ingredients, and request the bill.",
        "starter": "Good evening and welcome to Spice Garden! Table for one or two today? Here is our menu—would you like to start with something to drink?",
    },
    {
        "key": "meeting_communication",
        "title": "Meeting Communication",
        "partner_role": "Project Team Lead",
        "description": "Share project updates, propose ideas, and handle action items in a team meeting.",
        "starter": "Thanks everyone for joining our weekly sync. Let's start with a quick status update—how is your module progressing this week, and are there any blockers?",
    },
    {
        "key": "travel_conversation",
        "title": "Travel Conversation",
        "partner_role": "Airport Check-in & Hotel Desk Agent",
        "description": "Handle check-in, ask for directions, and resolve travel issues smoothly.",
        "starter": "Hello! Welcome to the help desk. May I see your booking reference or boarding pass? How can I assist you with your journey today?",
    },
    {
        "key": "group_discussion",
        "title": "Group Discussion",
        "partner_role": "GD Moderator & Co-Participant",
        "description": "Present structured arguments, agree/disagree politely, and summarize points.",
        "starter": "Welcome to today's Group Discussion. Our topic is: 'Is AI helping or hurting student creativity?' Would you like to share your opening perspective?",
    },
]

BADGE_DEFINITIONS = [
    {
        "code": "first_lesson",
        "name": "First Lesson Completed",
        "description": "Completed your very first English lesson.",
        "icon": "📘",
    },
    {
        "code": "grammar_master",
        "name": "Grammar Master",
        "description": "Scored 80% or higher on a Grammar Test.",
        "icon": "✍️",
    },
    {
        "code": "vocabulary_champion",
        "name": "Vocabulary Champion",
        "description": "Scored 80% or higher on a Vocabulary Test.",
        "icon": "📚",
    },
    {
        "code": "listening_star",
        "name": "Listening Star",
        "description": "Completed at least 3 listening exercises with 75%+ average.",
        "icon": "🎧",
    },
    {
        "code": "speaking_explorer",
        "name": "Speaking Explorer",
        "description": "Completed at least 3 voice or scheduled speaking sessions.",
        "icon": "🎙️",
    },
    {
        "code": "streak_7",
        "name": "7-Day Learning Streak",
        "description": "Practiced English consistently for 7 consecutive days.",
        "icon": "🔥",
    },
    {
        "code": "comm_expert",
        "name": "English Communication Expert",
        "description": "Earned 1000+ XP and completed 10+ lessons across levels.",
        "icon": "🏆",
    },
    {
        "code": "first_test",
        "name": "First Test Completed",
        "description": "Submitted your first English examination.",
        "icon": "📝",
    },
    {
        "code": "perfect_scorer",
        "name": "Perfect Scorer",
        "description": "Achieved 100% on any test or listening exercise.",
        "icon": "⭐",
    },
    {
        "code": "roleplay_starter",
        "name": "Roleplay Conversationalist",
        "description": "Completed an AI Roleplay conversation with feedback.",
        "icon": "🎭",
    },
]

SECURITY_QUESTIONS = [
    "What is the name of your first school?",
    "What is your favorite English word or book?",
    "What city were you born in?",
    "What is your mother's maiden name?",
    "What was the name of your childhood pet?",
]
