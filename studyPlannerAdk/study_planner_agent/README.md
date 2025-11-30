# Study Planner Agent (Gemini + Google ADK)

A multi-agent AI Study Planner that builds weekly schedules and coaches daily consistency.

## Features
- Multi-agent routing (Router, Profile, Planner, Coach agents)
- Gemini-powered study planning
- Persistent memory via local JSON logs
- Daily accountability tracking
- Works in CLI or ADK Web UI

---

## Setup

### 1. Install dependencies
pip install google-adk python-dotenv

### 2. Add API key
Create a `.env` file:
GOOGLE_API_KEY=YOUR_GEMINI_KEY

### 3. Run agent
cd studyPlannerAdk
python run_cli.py

## Sample Prompts

Make a DSA + ML study schedule for 2 hours daily

I finished arrays and ML basics today

How am I doing overall?

