# Advanced AI Ticketing System

## Project Overview
An intelligent internal ticketing platform that leverages AI to automatically analyze, categorize, route, and resolve support tickets. The system uses OpenAI's GPT-4o-mini to understand ticket content, determine severity, suggest appropriate departments/employees, and even auto-resolve common issues like password resets or FAQ queries.

## Problem Solved
Traditional ticketing systems require manual triage, leading to delays and inconsistent routing. This system automates the entire workflow:
- AI reads and understands every ticket
- Auto-resolves simple issues instantly
- Routes complex tickets to the right department with intelligent employee assignment based on skills, workload, and availability
- Provides full lifecycle management and analytics

## Tech Stack
- **Backend**: FastAPI (Python), SQLAlchemy ORM, SQLite
- **AI**: OpenAI GPT-4o-mini with structured JSON output
- **Frontend**: React 18, TailwindCSS, Recharts, Axios
- **Scheduling**: APScheduler for auto-escalation
- **Real-time**: Polling-based updates (bonus-ready for WebSockets)

## Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 16+
- OpenAI API key

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Add your OpenAI API key to .env
python init_db.py  # Creates database tables
python -m app.main