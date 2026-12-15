# SpeakPro AI – English Communication Academy

**Learn English | Listen | Speak | Practice | Test | Achieve**

SpeakPro AI is a complete, multi-module English Communication Learning Platform built with **Python**, **Streamlit** (100% native components), **SQLite**, **Plotly**, **Speech-to-Text / Text-to-Speech**, and the **Google Gemini API**.

---

## Features Overview

1. **Authentication & Profiles (`auth.py`)**: Welcome portal, individual student registration, PBKDF2-salted password hashing, login, logout, security-question password recovery, and persistent SQLite session management.
2. **Student Dashboard (`modules/dashboard.py`)**: Real-time XP, daily XP goals, learning streak, completed lessons, test marks, average percentage, speaking minutes, listening progress, earned badges, and 7-day Plotly progress charts.
3. **Structured English Learning (`modules/learning.py`)**: 23 lessons across **Beginner**, **Intermediate**, and **Advanced** levels with learning objectives, explanations, optional **Tamil explanations (தமிழ் விளக்கம்)**, audio pronunciation, interactive practice quizzes, and completion tracking.
4. **Listening Practice (`modules/listening.py`)**: Beginner/Intermediate/Advanced audio lessons and daily conversations with audio synthesis, replay, transcripts, auto-graded MCQs, and progress reports.
5. **Tests & Examinations (`modules/tests.py`)**: 8 exam categories (Grammar, Vocabulary, Listening, Reading, Sentence Formation, Speaking Assessment, Weekly Test, Final Level Examination) with MCQ, fill-in-the-blank, sentence correction, exam timer, automatic evaluation, verified answer review, and Gemini AI verified question generation.
6. **Marks & Performance Analytics (`modules/performance.py`)**: Subject-wise breakdown, `Percentage = (Obtained Marks / Total Marks) * 100`, previous-test delta comparison, Plotly trend charts, and personalized AI study recommendations.
7. **AI Personal English Tutor (`modules/ai_assistant.py`)**: Google Gemini chat & specialized modes for grammar correction, sentence improvement, Tamil-to-English & English-to-Tamil explanations, email drafting, and personalized guidance.
8. **Voice & Speaking Practice (`modules/speaking.py`)**: Microphone voice recording (`st.audio_input`), WAV audio diagnostics, Speech-to-Text with honest accuracy notes, TTS model audio, read-aloud comparison, and AI rubric evaluation (Fluency, Grammar, Vocabulary, Pronunciation, Sentence Formation).
9. **AI Video Communication (`modules/video_lessons.py`)**: Categorized video playback, comprehension quizzes, AI-generated dialogue scripts, and video-based roleplay.
10. **Speaking Practice Scheduler (`modules/scheduler.py`)**: Morning/Afternoon/Evening slots, date/time selection, live session timer, session history, and daily speaking minutes tracking.
11. **AI Roleplay (`modules/roleplay.py`)**: 8 realistic conversation scenarios (Job Interview, College Intro, Classroom, Shopping, Restaurant, Meeting, Travel, Group Discussion) with post-session corrections.
12. **Achievements & Certificates (`modules/achievements.py`)**: Real milestone badges, leaderboard, XP rank progression, and downloadable PNG/PDF course completion certificates.
13. **Communication Hub (`modules/extras.py`)**: English Dictionary, Word of the Day, Daily English Challenge, Grammar Reference, Personal Notes, Revision Centre, Weakness Analysis, Learning Goals, Progress Reminders, and Student Feedback.
14. **Role-Based Admin Dashboard (`modules/admin.py`)**: Student directory, CSV export, analytics charts, lesson/question/audio/video management, and feedback review.

---

## Step-by-Step Beginner Setup Guide

### 1. Python Installation
- Install **Python 3.10 or higher** (recommended: Python 3.12) from [https://www.python.org/downloads/](https://www.python.org/downloads/).
- During Windows installation, check **"Add Python to PATH"**.
- Verify in a terminal:
  ```bash
  python --version
  ```

### 2. Project Setup & Dependency Installation
Open a terminal inside the `speakpro_ai` folder:
```bash
cd speakpro_ai
python -m venv .venv
```
Activate the virtual environment:
- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```
Install all required Python packages:
```bash
pip install -r requirements.txt
```

### 3. Google Gemini API Setup
1. Visit Google AI Studio: [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey) and create an API key.
2. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```
   *(On macOS/Linux use `cp .env.example .env`)*
3. Open `.env` in a text editor and paste your real key:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```
> **Security Note:** Never commit `.env` or hardcode your API key in `.py` files.

### 4. SQLite Database Setup
The SQLite database (`data/speakpro.db`) initializes **automatically** the first time you run the app (or when calling `init_db()`). It creates all tables and seeds the full Beginner/Intermediate/Advanced lessons, listening tracks, verified exam questions, video lessons, and a default Administrator account.

Default Admin Login (change password after first login via **My Profile**):
- **Username:** `admin` (configurable via `ADMIN_USERNAME` in `.env`)
- **Password:** `Admin@123` (configurable via `ADMIN_INITIAL_PASSWORD` in `.env`)

Students can register their own individual accounts directly on the **New Student Registration** tab.

### 5. Exact Command to Run the Application
From inside the `speakpro_ai` directory:
```bash
streamlit run app.py
```
Your browser will open automatically at `http://localhost:8501`.

---

## Project Structure

```text
speakpro_ai/
├── .streamlit/
│   └── config.toml
├── app.py
├── auth.py
├── config.py
├── database.py
├── requirements.txt
├── .env.example
├── README.md
├── modules/
│   ├── __init__.py
│   ├── achievements.py
│   ├── admin.py
│   ├── ai_assistant.py
│   ├── dashboard.py
│   ├── extras.py
│   ├── learning.py
│   ├── listening.py
│   ├── performance.py
│   ├── roleplay.py
│   ├── scheduler.py
│   ├── speaking.py
│   ├── tests.py
│   └── video_lessons.py
├── utils/
│   ├── __init__.py
│   ├── ai_service.py
│   ├── certificates.py
│   ├── scoring.py
│   ├── seed_data.py
│   └── speech_service.py
└── data/
    ├── lessons/
    ├── audio/
    └── videos/
```
