# ExcuseIQ — Intelligent Excuse Generator
> **"Think Fast. Explain Smart."**

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![Flask 3.1](https://img.shields.io/badge/flask-3.1-black.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Database: SQLite](https://img.shields.io/badge/database-SQLite%20ORM-lightgrey.svg)](https://www.sqlite.org/)

**ExcuseIQ** is a premium, modern, AI-powered communication web application designed to help users generate context-aware, natural, respectful explanations for delays, unexpected conflicts, and real-life curveballs across 12 distinct categories. 

Built with a dark futuristic glassmorphism aesthetic inspired by Linear, Stripe, and modern AI platforms, it combines a **zero-dependency offline contextual intelligence engine** with optional **Google Gemini LLM hybrid cloud enhancements**.

---

## 🌟 Key Features

### 1. Intelligent Generation Engine
- **Context-Aware Synthesis**: Deeply analyzes the user's circumstances, urgency, relationship dynamics, and sentiment without inventing fake tragedies or bizarre excuses.
- **3 Distinct Variations**:
  - 🌿 **Simple & Natural**: Direct, honest, relatable, and everyday.
  - 💼 **Professional & Polite**: Diplomatic, respectful, accountable, and structured.
  - 💡 **Creative & Friendly**: Engaging, warm, empathetic, and proactive.
- **12 Real-Life Situations**:
  - College / University
  - School
  - Office / Workplace
  - Late Arrival
  - Assignment Submission
  - Meeting
  - Family Function
  - Social Gathering
  - Missing an Event
  - Personal Commitments
  - Travel Problems
  - Other
- **9 Specialized Tones**: Professional, Polite, Casual, Friendly, Formal, Humorous, Creative, Convincing, Short and Simple.
- **Trilingual Fluency**: English, pure Hindi (हिन्दी), and conversational Hinglish.
- **5 Output Medium Formats**:
  - 📱 **WhatsApp Message**: Natural conversational format with emoji accents.
  - ✉️ **Email**: Complete with formal `Subject:` line, salutation, body, and sign-off.
  - 📑 **Formal Letter**: Structured with date, recipient, formal statement, and sign-off.
  - 🗣️ **Face-to-Face Explanation**: Conversational spoken wording with vocal delivery cues.
  - 💬 **Short Text Message (SMS)**: Concise, compact, and under 160 characters.
- **Excuse Strength Selector**: Simple (direct), Balanced (informative + polite), Detailed (high accountability + proactive recovery plan).
- **Smart Suggestions**: One-click contextual scenario chips populated dynamically per situation.

### 2. Advanced Tools & Interactive Studio
- **AI Tone Transformer**: Instant single-click tone metamorphosis on any generated card without retyping.
- **Language Converter**: Seamlessly translate any response between English, Hindi, and Hinglish.
- **Privacy Mode**: One-click complete deletion and purge of all local generation history.
- **Favorites & History**: SQLite ORM persistence with live search, filters, and deletion.
- **1-Click Copy & TXT Download**: Instant clipboard copying with feedback toasts and formatted `.txt` file export.
- **Admin Analytics Dashboard**: Protected control room showing registered users, total generated excuses, most popular situations & tones distribution, and recent activity logs.

### 3. Premium UI/UX Design
- Dark premium theme with deep navy and black backgrounds (`#080a11`, `#0e121d`).
- Purple, electric blue, and cyan gradient accents (`linear-gradient(135deg, #6366f1, #a855f7, #06b6d4)`).
- Glassmorphism cards with backdrop blur, border glow, and subtle shadows.
- Smooth typewriter animations and reactive state updates.
- 100% responsive for desktop, tablets, and smartphones.

---

## 📸 Visual Preview & Screenshots

### Application Flow
```
┌────────────────────────────────────────────────────────┐
│                        ExcuseIQ                        │
│             "Think Fast. Explain Smart."               │
├──────────────────────────┬─────────────────────────────┤
│  01. Select Situation    │   Crafted Explanations      │
│  [ Office / Workplace ▾] │                             │
│                          │  ┌────────────────────────┐ │
│  02. Context Details     │  │ 🌿 Simple & Natural    │ │
│  [ "Metro delayed..."  ] │  │ "Due to transit..."    │ │
│                          │  └────────────────────────┘ │
│  03. Tone & Language     │  ┌────────────────────────┐ │
│  [ Professional ▾] [EN ▾]│  │ 💼 Professional       │ │
│                          │  │ "Please be advised..." │ │
│  04. Output Medium       │  └────────────────────────┘ │
│  [ WhatsApp Message   ▾] │  ┌────────────────────────┐ │
│                          │  │ 💡 Creative & Friendly │ │
│  [⚡ GENERATE SMART EXCUSE]│ "Hope all is well..."   │ │
│                          │  └────────────────────────┘ │
└──────────────────────────┴─────────────────────────────┘
```

---

## 🏗️ Architecture & Technology Stack

- **Backend**: Python 3.11+ / 3.14, Flask 3.1, Flask-SQLAlchemy 3.1, Flask-Login 0.6, Werkzeug, python-dotenv
- **Frontend**: Modern HTML5, CSS3 Glassmorphism, Vanilla JS (ES6+), Font Awesome 6, Google Fonts (Outfit, Plus Jakarta Sans, JetBrains Mono)
- **Database**: SQLite with SQLAlchemy ORM (auto-migrated on startup)
- **AI Intelligence**: Custom rule-based contextual keyword & linguistic synthesizer + optional Google Gemini API fallback
- **Server Deployment**: Gunicorn (Linux/Render/Cloud), Waitress (Windows/Cross-platform)

```
ExcuseIQ/
├── app.py                      # Application entry point & factory
├── config.py                   # Application configuration & env loader
├── requirements.txt            # Production dependencies
├── Procfile                    # Render / Heroku process declaration
├── .env.example                # Environment variables template (safe placeholders)
├── .gitignore                  # Git ignore rules for venv, DB, secrets, and caches
├── run.bat                     # Windows 1-click startup launcher
├── README.md                   # Complete documentation
│
├── backend/
│   ├── __init__.py             # Package marker
│   ├── database.py             # SQLAlchemy instance
│   ├── models.py               # User, GenerationHistory, Favorite, AnalyticsEvent
│   ├── authentication.py       # LoginManager & auth helpers
│   ├── generator.py            # Core generation engine, taxonomy & variations
│   ├── ai_engine.py            # Gemini LLM integration with graceful fallback
│   ├── translator.py           # English / Hindi / Hinglish translation engine
│   └── routes.py               # Blueprint for pages and REST API endpoints
│
├── templates/
│   ├── base.html               # Master layout with navbar, footer, modals & toast
│   ├── index.html              # Modern SaaS landing page with live quick demo
│   ├── dashboard.html          # Main ExcuseIQ Response Studio
│   ├── login.html              # User authentication login
│   ├── register.html           # User authentication registration
│   ├── history.html            # Generation history viewer with privacy purge
│   ├── favorites.html          # Saved favorite responses gallery
│   ├── admin_login.html        # Admin gatekeeper
│   └── admin.html              # Admin analytics dashboard
│
├── static/
│   ├── css/style.css           # Premium dark glassmorphic styling
│   └── js/main.js              # Interactive frontend logic & API handlers
│
└── instance/
    └── excuseiq.db             # Auto-generated SQLite database (git-ignored)
```

---

## 🚀 Getting Started Locally

### 1. Prerequisites
- Python 3.11 or newer (Python 3.11, 3.12, 3.13, 3.14 supported)
- Git

### 2. Clone the Repository
```bash
git clone https://github.com/your-username/IntelligentExcuseGenerator.git
cd IntelligentExcuseGenerator
```

### 3. Setup Virtual Environment
```bash
# Windows
py -m venv .venv

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Dependencies
```bash
# Windows
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# macOS / Linux
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

Configuration in `.env`:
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

### 6. Run the Application
```bash
# Windows (Direct via venv)
.\.venv\Scripts\python.exe app.py

# Windows (One-Click batch file)
.\run.bat

# macOS / Linux
python app.py
```
Open your browser and navigate to:
👉 **`http://127.0.0.1:5000`**

- **Main Studio**: `http://127.0.0.1:5000/dashboard`
- **Admin Portal**: `http://127.0.0.1:5000/admin` *(Default login: `admin` / `admin123`)*

---

## 🧪 Automated Testing

Run the included comprehensive test suite covering all 10 core integration scenarios:

```bash
# Windows
.\.venv\Scripts\python.exe test_app.py

# macOS / Linux
python test_app.py
```

Test coverage includes:
- Page routing (`/`, `/dashboard`, `/login`, `/register`, `/history`, `/favorites`, `/admin`)
- Contextual generation in English, Hindi, and Hinglish across situations
- AI Tone Transformer API
- Multi-language translation engine
- Smart suggestion endpoints
- User registration, session login, and logout
- Favorites CRUD operations
- Generation history & Privacy Mode purge
- .TXT export generation
- Admin authentication & real-time metric calculations

---

## 🌐 Deployment to Render

1. Create a new **Web Service** on [Render.com](https://render.com).
2. Connect your GitHub repository.
3. Configure service settings:
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
4. Configure Environment Variables in Render:
   - `SECRET_KEY`: `<Generate a random 32+ character string>`
   - `FLASK_DEBUG`: `false`
   - `DATABASE_URL`: `sqlite:///instance/excuseiq.db`
   - `ADMIN_USERNAME`: `<your-admin-user>`
   - `ADMIN_PASSWORD`: `<your-secure-password>`
   - `GEMINI_API_KEY`: *(Optional)* `<your-gemini-api-key>`

---

## 🛡️ Security & Privacy

- **Password Hashing**: Protected with Werkzeug's `scrypt` / `pbkdf2:sha256` salted hashing.
- **SQL Injection Defense**: 100% parameterization via SQLAlchemy ORM.
- **Privacy Mode**: Users can purge their entire generation history and logs with one click.
- **Zero Hallucination Policy**: Contextual generators anchor responses to genuine facts provided by the user.
- **Git Safety**: Secrets (`.env`), virtual environments (`.venv`), and local database files are excluded by `.gitignore`.

---

## 🔮 Future Improvements

- [ ] **Slack & Discord Bot**: Directly generate smart explanations from chat commands (`/excuse`).
- [ ] **WhatsApp Direct Dispatch**: One-tap sending directly via WhatsApp Web / API deep links.
- [ ] **Voice Audio Simulation**: Listen to spoken delivery guidance for face-to-face explanations using Web Speech API.
- [ ] **Custom Corporate Personas**: Allow users to save their personal tone profiles and communication styles.
- [ ] **Progressive Web App (PWA)**: Offline-first mobile installable app.

---

## 👤 Author & Acknowledgments

- **Author**: Ayush
- **Project**: ExcuseIQ — Intelligent Excuse Generator
- **Inspiration**: Modern developer platforms, contemporary AI interfaces, and everyday human communication challenges.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
