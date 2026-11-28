# ExcuseIQ — Intelligent Excuse Generator
> **"Think Fast. Explain Smart."**

ExcuseIQ is a premium, modern, AI-powered communication web platform built with Python, Flask, SQLAlchemy, and a hybrid rule-based + LLM intelligence engine. It helps users generate context-aware, natural, respectful explanations for delays, unexpected conflicts, and real-life curveballs across 12 distinct categories.

---

## 🌟 Key Features

1. **Intelligent Generation Engine**:
   - **Context-Aware**: Analyzes real user circumstances without inventing fake tragedies.
   - **3 Distinct Variations**:
     - *Simple & Natural* (Honest & direct)
     - *Professional & Polite* (Diplomatic & structured)
     - *Creative & Friendly* (Warm, engaging & reassuring)
   - **12 Real-Life Situations**: College/University, School, Office/Workplace, Late Arrival, Assignment Submission, Meeting, Family Function, Social Gathering, Missing an Event, Personal Commitments, Travel Problems, Other.
   - **9 Specialized Tones**: Professional, Polite, Casual, Friendly, Formal, Humorous, Creative, Convincing, Short and Simple.
   - **Trilingual Fluency**: English, pure Hindi (हिन्दी), and contemporary conversational Hinglish.
   - **5 Output Medium Formats**: WhatsApp Message, Email (with Subject and sign-off), Formal Letter, Face-to-Face Explanation, Short Text Message (SMS).
   - **Excuse Strength Selector**: Simple, Balanced, Detailed.
   - **Smart Suggestions**: One-click contextual scenario chips for instant autofill.

2. **Advanced Toolset**:
   - **AI Tone Transformer**: Instant single-click tone metamorphosis on any generated card.
   - **Language Converter**: Translate on the fly between English, Hindi, and Hinglish.
   - **Privacy Mode**: One-click complete deletion of generation logs and local records.
   - **Favorites & History**: SQLite ORM persistence with search, filtering, and delete.
   - **1-Click Copy & TXT Download**: Formatted text files ready to share.
   - **Admin Analytics Dashboard**: Protected control room with user counts, generation totals, category popularity distribution, and live activity logs.

3. **Modern UI/UX**:
   - Dark theme (`#080a11`, `#0e121d`) with purple, electric blue, and cyan gradient neon accents.
   - Glassmorphism cards with backdrop blur and border glows.
   - Smooth typewriter animations and reactive state updates.
   - 100% responsive for desktop, tablets, and smartphones.

---

## 🏗️ Architecture & Technology Stack

- **Backend**: Python 3.11+ / 3.14+, Flask 3.1, Flask-SQLAlchemy 3.1, Flask-Login 0.6, Werkzeug, python-dotenv
- **Frontend**: Modern HTML5, CSS3 Glassmorphism, Vanilla JS (ES6+), Font Awesome 6, Google Fonts (Outfit, Plus Jakarta Sans, JetBrains Mono)
- **Database**: SQLite with SQLAlchemy ORM (auto-migrated on startup)
- **AI Intelligence**: Custom rule-based contextual keyword & linguistic synthesizer + optional Google Gemini API fallback
- **Server Deployment**: Gunicorn (Linux/Render/Cloud), Waitress (Windows/Cross-platform)

```
ExcuseIQ/
├── app.py                  # Application entry point & factory
├── config.py               # Application configuration & env loader
├── requirements.txt        # Production dependencies
├── Procfile                # Render / Heroku process declaration
├── .env.example            # Environment variables template
├── README.md               # Complete documentation
│
├── backend/
│   ├── __init__.py         # Package marker
│   ├── database.py         # SQLAlchemy instance
│   ├── models.py           # User, GenerationHistory, Favorite, AnalyticsEvent
│   ├── authentication.py   # LoginManager & auth helpers
│   ├── generator.py        # Core generation engine, taxonomy & variations
│   ├── ai_engine.py        # Gemini LLM integration with graceful fallback
│   ├── translator.py       # English / Hindi / Hinglish translation engine
│   └── routes.py           # Blueprint for pages and REST API endpoints
│
├── templates/
│   ├── base.html           # Master layout with navbar, footer, modals & toast
│   ├── index.html          # Modern SaaS landing page with live quick demo
│   ├── dashboard.html      # Main ExcuseIQ Response Studio
│   ├── login.html          # User authentication login
│   ├── register.html       # User authentication registration
│   ├── history.html        # Generation history viewer with privacy purge
│   ├── favorites.html      # Saved favorite responses gallery
│   ├── admin_login.html    # Admin gatekeeper
│   └── admin.html          # Admin analytics dashboard
│
├── static/
│   ├── css/style.css       # Premium dark glassmorphic styling
│   └── js/main.js          # Interactive frontend logic & API handlers
│
└── instance/
    └── excuseiq.db         # Auto-generated SQLite database
```

---

## 🚀 Getting Started Locally

### 1. Prerequisites
- Python 3.11 or newer

### 2. Setup Virtual Environment
```bash
# Windows
py -m venv .venv
.\.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Default `.env` values:
```ini
SECRET_KEY=excuseiq-super-secure-secret-key-change-in-production
DATABASE_URL=sqlite:///instance/excuseiq.db
FLASK_DEBUG=true

# Optional: Add Google Gemini API key to enable hybrid cloud LLM enhancements
# If omitted, ExcuseIQ works completely offline on its built-in intelligence engine
GEMINI_API_KEY=

# Administrative Portal Credentials
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
```

### 5. Run the Application
```bash
python app.py
```
Open your browser and navigate to:
**`http://127.0.0.1:5000`**

---

## 🌐 Deployment to Render

1. Create a new **Web Service** on [Render.com](https://render.com).
2. Connect your repository.
3. Configure settings:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
4. Add Environment Variables:
   - `SECRET_KEY`: `<Generate a 32+ character random secret>`
   - `FLASK_DEBUG`: `false`
   - `DATABASE_URL`: `sqlite:///instance/excuseiq.db` (or a persistent Render disk path / PostgreSQL URI)
   - `ADMIN_USERNAME`: `<your-admin-user>`
   - `ADMIN_PASSWORD`: `<your-strong-admin-pass>`
   - `GEMINI_API_KEY`: *(Optional)* `<your-gemini-key>`

---

## 🛡️ Security & Privacy

- **Password Hashing**: Secure salted hashes via Werkzeug (`pbkdf2:sha256`).
- **SQL Injection Defense**: 100% parameterization via SQLAlchemy ORM.
- **Privacy Mode**: Users can purge their entire generation history and logs with one click.
- **Zero Hallucination Policy**: Contextual generators anchor responses to genuine facts provided by user.

---

## 📄 License
MIT License © 2026 ExcuseIQ.
