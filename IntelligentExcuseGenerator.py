from pathlib import Path
import zipfile, textwrap, os

root = Path("/mnt/data/ExcuseIQ")
files = {
"app.py": r'''
import os
from flask import Flask, render_template, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from io import BytesIO
from dotenv import load_dotenv
from backend.generator import generate_responses, transform_tone

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-development-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///excuseiq.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Generation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    situation = db.Column(db.String(80), nullable=False)
    context = db.Column(db.Text, nullable=False)
    tone = db.Column(db.String(40), nullable=False)
    language = db.Column(db.String(20), nullable=False)
    length = db.Column(db.String(20), nullable=False)
    responses = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    response = db.Column(db.Text, nullable=False)
    situation = db.Column(db.String(80), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        username, email, password = (data.get(k, "").strip() for k in ("username", "email", "password"))
        if not username or not email or len(password) < 8:
            return jsonify(ok=False, error="Enter a username, email, and password of at least 8 characters."), 400
        if User.query.filter((User.username == username) | (User.email == email)).first():
            return jsonify(ok=False, error="That username or email is already registered."), 409
        user = User(username=username, email=email, password_hash=generate_password_hash(password))
        db.session.add(user); db.session.commit(); login_user(user)
        return jsonify(ok=True)
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        user = User.query.filter_by(email=data.get("email", "").strip()).first()
        if not user or not check_password_hash(user.password_hash, data.get("password", "")):
            return jsonify(ok=False, error="Incorrect email or password."), 401
        login_user(user)
        return jsonify(ok=True)
    return render_template("auth.html", mode="login")

@app.post("/logout")
@login_required
def logout():
    logout_user()
    return jsonify(ok=True)

@app.post("/api/generate")
def api_generate():
    data = request.get_json(silent=True) or {}
    situation = (data.get("situation") or "Other").strip()[:80]
    context = (data.get("context") or "").strip()[:1000]
    tone = (data.get("tone") or "Polite").strip()
    language = (data.get("language") or "English").strip()
    length = (data.get("length") or "Medium").strip()
    if len(context) < 3:
        return jsonify(error="Please describe your situation in a little more detail."), 400
    if tone not in ["Professional", "Polite", "Casual", "Friendly", "Formal", "Humorous", "Creative", "Convincing"]:
        tone = "Polite"
    if language not in ["English", "Hindi", "Hinglish"]:
        language = "English"
    if length not in ["Very Short", "Short", "Medium", "Detailed"]:
        length = "Medium"
    results = generate_responses(situation, context, tone, language, length)
    record = Generation(user_id=current_user.id if current_user.is_authenticated else None,
                        situation=situation, context=context, tone=tone, language=language,
                        length=length, responses=results)
    db.session.add(record); db.session.commit()
    return jsonify(responses=results, generation_id=record.id)

@app.post("/api/transform")
def api_transform():
    data = request.get_json(silent=True) or {}
    source = (data.get("text") or "").strip()
    tone = (data.get("tone") or "Polite").strip()
    if not source:
        return jsonify(error="Enter a response to transform."), 400
    return jsonify(text=transform_tone(source, tone))

@app.get("/api/history")
@login_required
def history():
    rows = Generation.query.filter_by(user_id=current_user.id).order_by(Generation.created_at.desc()).limit(50).all()
    return jsonify(items=[{"id":r.id, "situation":r.situation, "context":r.context,
                           "created":r.created_at.strftime("%d %b %Y, %I:%M %p") if r.created_at else "",
                           "responses":r.responses} for r in rows])

@app.get("/api/favorites")
@login_required
def favorites():
    rows = Favorite.query.filter_by(user_id=current_user.id).order_by(Favorite.created_at.desc()).all()
    return jsonify(items=[{"id":r.id, "response":r.response, "situation":r.situation} for r in rows])

@app.post("/api/favorites")
@login_required
def add_favorite():
    data = request.get_json(silent=True) or {}
    response = (data.get("response") or "").strip()
    situation = (data.get("situation") or "Other").strip()[:80]
    if not response:
        return jsonify(error="Nothing to save."), 400
    db.session.add(Favorite(user_id=current_user.id, response=response, situation=situation))
    db.session.commit()
    return jsonify(ok=True)

@app.delete("/api/favorites/<int:item_id>")
@login_required
def delete_favorite(item_id):
    item = Favorite.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    db.session.delete(item); db.session.commit()
    return jsonify(ok=True)

@app.get("/download")
def download():
    text = request.args.get("text", "")[:5000]
    return send_file(BytesIO(text.encode("utf-8")), mimetype="text/plain",
                     as_attachment=True, download_name="excuseiq-response.txt")

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "true").lower() == "true")
''',
"backend/__init__.py": "",
"backend/generator.py": r'''
import re
import random

def _clean(text):
    return re.sub(r"\s+", " ", text).strip().rstrip(" .")

def _shorten(text, length):
    if length == "Very Short":
        return text.split(".")[0] + "."
    if length == "Short":
        return text[:190].rsplit(" ", 1)[0].rstrip(" ,;") + ("…" if len(text) > 190 else "")
    if length == "Detailed":
        return text + " I appreciate your understanding and will keep you updated if anything changes."
    return text

def generate_responses(situation, context, tone="Polite", language="English", length="Medium"):
    """Offline context-aware generator. Uses user's real context; does not invent emergencies."""
    context = _clean(context)
    subject = situation.lower()
    if language == "Hindi":
        base = [
            f"{context} के कारण मुझे थोड़ी परेशानी हो रही है। इसलिए {situation.lower()} के मामले में मुझे थोड़ी छूट चाहिए। असुविधा के लिए क्षमा चाहता/चाहती हूँ।",
            f"मैं आपको पहले से बताना चाहता/चाहती हूँ कि {context}। कृपया मेरी स्थिति समझें। मैं जल्द से जल्द इसे संभालने की कोशिश करूँगा/करूँगी।",
            f"इस समय {context} की वजह से मेरे लिए {situation.lower()} को समय पर पूरा करना मुश्किल हो रहा है। आपके धैर्य और समझ के लिए धन्यवाद।"
        ]
    elif language == "Hinglish":
        base = [
            f"{context} ki wajah se mujhe thodi difficulty ho rahi hai. Isliye {subject} ke liye mujhe thoda time/support chahiye. Sorry for the inconvenience.",
            f"Main pehle hi inform karna chahta/chahti hoon ki {context}. Please meri situation samajhne ki koshish karein. Main ise jaldi manage kar lunga/lungi.",
            f"Abhi {context} ki wajah se {subject} ko time par manage karna difficult ho raha hai. Thanks for understanding."
        ]
    else:
        base = [
            f"I'm sorry, but {context}. This is affecting my ability to manage {subject} as planned. I appreciate your understanding.",
            f"I wanted to let you know in advance that {context}. Could you please allow me a little flexibility with {subject}? I'll keep you updated.",
            f"Unfortunately, {context}. I understand the inconvenience this may cause, and I appreciate your patience while I work through it."
        ]

    # Tone adjustments are deliberately transparent rather than fabricating facts.
    if tone == "Formal" or tone == "Professional":
        base = [s.replace("I'm sorry, but", "I regret to inform you that").replace("Could you please", "I would appreciate it if you could") for s in base]
    elif tone == "Casual" or tone == "Friendly":
        base = [s.replace("I appreciate your understanding.", "Thanks for understanding!").replace("I wanted to let you know in advance that", "Just wanted to let you know that") for s in base]
    elif tone == "Humorous":
        base = [s + (" I promise I'm trying to get things back on track!" if language == "English" else "") for s in base]

    labels = ["Simple & Natural", "Professional & Polite", "Friendly & Flexible"]
    return [{"label": labels[i], "text": _shorten(base[i], length)} for i in range(3)]

def transform_tone(text, tone):
    text = _clean(text)
    if tone in ("Formal", "Professional"):
        return "I would like to respectfully inform you that " + text[0].lower() + text[1:]
    if tone in ("Casual", "Friendly"):
        return text.replace("I would like to respectfully inform you that ", "Just wanted to let you know that ")
    if tone == "Short":
        return text.split(".")[0] + "."
    return text
''',
"templates/index.html": r'''
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>ExcuseIQ — Think Fast. Explain Smart.</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
<header class="nav"><a class="brand" href="/"> <span class="brand-icon">✦</span> Excuse<span>IQ</span></a>
<nav><a href="#features">Features</a><a href="#how">How it works</a></nav>
<div class="nav-actions">{% if current_user.is_authenticated %}<span class="welcome">Hi, {{ current_user.username }}</span><button class="ghost" id="logoutBtn">Log out</button>{% else %}<a class="ghost" href="/login">Log in</a><a class="small-cta" href="/register">Create account</a>{% endif %}</div></header>
<main>
<section class="hero">
 <div class="eyebrow"><span class="pulse"></span> YOUR EVERYDAY COMMUNICATION COPILOT</div>
 <h1>Find the right words.<br><span>Right when you need them.</span></h1>
 <p class="hero-copy">Turn a tricky situation into a thoughtful, clear explanation. Choose your tone, add your context, and let ExcuseIQ help you communicate with confidence.</p>
 <a class="primary-btn" href="#generator">Create a response <span>↗</span></a>
 <div class="hero-note">✦ Context-aware · 3 variations · English, Hindi & Hinglish</div>
 <div class="orb orb-one"></div><div class="orb orb-two"></div>
</section>
<section class="workspace" id="generator">
 <div class="section-heading"><div><div class="eyebrow">THE RESPONSE STUDIO</div><h2>Let's find your words.</h2></div><span class="live-tag"><i></i> Offline-ready engine</span></div>
 <div class="studio-grid">
  <div class="panel form-panel">
   <label>01 <span>What's the situation?</span></label>
   <select id="situation"><option>College / University</option><option>School</option><option>Office / Workplace</option><option>Late Arrival</option><option>Assignment Submission</option><option>Meeting</option><option>Family Function</option><option>Social Gathering</option><option>Missing an Event</option><option>Personal Commitments</option><option>Travel Problems</option><option>Other</option></select>
   <label>02 <span>Give us the context</span></label>
   <textarea id="context" maxlength="1000" placeholder="Tell us what actually happened. For example: My bus was delayed and I may arrive 20 minutes late..."></textarea>
   <div class="counter"><span>Keep it honest and specific.</span><span id="count">0 / 1000</span></div>
   <div class="two-fields"><div><label>03 <span>Tone</span></label><select id="tone"><option>Polite</option><option>Professional</option><option>Formal</option><option>Casual</option><option>Friendly</option><option>Humorous</option><option>Creative</option><option>Convincing</option></select></div>
   <div><label>04 <span>Language</span></label><select id="language"><option>English</option><option>Hindi</option><option>Hinglish</option></select></div></div>
   <label>05 <span>Length</span></label><div class="length-options"><button class="length active" data-length="Medium">Medium</button><button class="length" data-length="Very Short">Tiny</button><button class="length" data-length="Short">Short</button><button class="length" data-length="Detailed">Detailed</button></div>
   <button class="generate-btn" id="generateBtn">✦ Generate smart responses <span>→</span></button>
   <p class="microcopy">Your context is used to shape the response. The generator won't invent facts.</p>
  </div>
  <div class="results-column">
   <div class="results-top"><div><div class="eyebrow">YOUR OPTIONS</div><h3>Responses, refined.</h3></div><span id="resultStatus">Waiting for your context</span></div>
   <div id="results" class="results-empty"><div class="empty-icon">✧</div><h3>Your next words start here.</h3><p>Fill in the situation and context. We'll create three response styles for you to choose from.</p></div>
  </div>
 </div>
</section>
<section class="features" id="features"><div class="eyebrow">MADE FOR REAL LIFE</div><h2>Small moments. Better communication.</h2><div class="feature-grid">
 <article class="feature-card"><div class="feature-icon">◈</div><h3>Context-aware</h3><p>Responses are shaped around the details you provide, not just a generic template.</p></article>
 <article class="feature-card"><div class="feature-icon">文</div><h3>Your language</h3><p>Write in English, Hindi, or Hinglish and choose the style that feels natural.</p></article>
 <article class="feature-card"><div class="feature-icon">↗</div><h3>Ready to share</h3><p>Copy a response or download it as a text file in one click.</p></article>
 </div></section>
<section class="how" id="how"><div class="eyebrow">THREE SIMPLE STEPS</div><h2>From situation to solution.</h2><div class="steps"><div><b>01</b><h3>Share the context</h3><p>Explain what's happening in your own words.</p></div><div><b>02</b><h3>Set your style</h3><p>Pick a tone, language, and response length.</p></div><div><b>03</b><h3>Choose your words</h3><p>Compare three options and copy the one that fits.</p></div></div></section>
</main>
<footer><a class="brand" href="/"><span class="brand-icon">✦</span> Excuse<span>IQ</span></a><p>Think fast. Explain smart. Communicate honestly.</p><small>© 2026 ExcuseIQ · Built with Python & Flask</small></footer>
<div id="toast" class="toast"></div>
<script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body></html>
''',
"templates/auth.html": r'''
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ mode|title }} · ExcuseIQ</title><link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}"></head>
<body class="auth-body"><a class="brand auth-brand" href="/"><span class="brand-icon">✦</span> Excuse<span>IQ</span></a><form class="auth-card" id="authForm"><div class="eyebrow">EXCUSEIQ ACCOUNT</div><h1>{{ 'Create your account' if mode == 'register' else 'Welcome back' }}</h1><p>{{ 'Save your favorite responses and revisit your history.' if mode == 'register' else 'Log in to continue to your response studio.' }}</p>
{% if mode == 'register' %}<label>Username</label><input name="username" required minlength="3" placeholder="Your name">{% endif %}
<label>Email</label><input name="email" type="email" required placeholder="you@example.com"><label>Password</label><input name="password" type="password" required minlength="8" placeholder="At least 8 characters"><button class="generate-btn" type="submit">{{ 'Create account' if mode == 'register' else 'Log in' }} →</button><div class="auth-error" id="authError"></div><small>{% if mode == 'register' %}Already have an account? <a href="/login">Log in</a>{% else %}New to ExcuseIQ? <a href="/register">Create account</a>{% endif %}</small></form><script>
document.getElementById('authForm').addEventListener('submit',async e=>{e.preventDefault();const f=new FormData(e.target);const r=await fetch(location.pathname,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(f))});const d=await r.json();if(d.ok)location.href='/';else document.getElementById('authError').textContent=d.error||'Something went wrong.';});
</script></body></html>
''',
"static/css/style.css": r'''
:root{--bg:#090b14;--panel:#111522;--line:#252b3c;--muted:#9299ad;--text:#f4f5fb;--purple:#9b7cff;--cyan:#6be4e1}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--text);font-family:'DM Sans',sans-serif}a{color:inherit;text-decoration:none}.nav{height:78px;max-width:1180px;margin:auto;padding:0 28px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #ffffff0c}.brand{font:700 22px 'Space Grotesk';letter-spacing:-1px}.brand>span:last-child{color:var(--purple)}.brand-icon{display:inline-grid;place-items:center;background:#9b7cff20;color:var(--purple);width:30px;height:30px;border-radius:10px;margin-right:7px}.nav nav{display:flex;gap:32px;color:#b7bdce;font-size:13px}.nav-actions{display:flex;align-items:center;gap:18px;font-size:13px}.ghost{background:transparent;border:0;color:#c7cadd;cursor:pointer;font:inherit}.small-cta{background:#fff;color:#11131b;padding:10px 16px;border-radius:9px;font-weight:700}.hero{min-height:555px;text-align:center;position:relative;overflow:hidden;padding:112px 20px 90px}.eyebrow{font-size:10px;font-weight:700;letter-spacing:2px;color:#a99aff}.pulse,.live-tag i{display:inline-block;width:7px;height:7px;border-radius:50%;background:#6be4b0;margin-right:8px;box-shadow:0 0 14px #6be4b0}.hero h1{font:700 clamp(42px,6vw,72px)/1.08 'Space Grotesk';letter-spacing:-3px;margin:26px 0 20px}.hero h1 span{background:linear-gradient(95deg,#a58cff,#6be4e1);-webkit-background-clip:text;background-clip:text;color:transparent}.hero-copy{max-width:620px;margin:0 auto;color:var(--muted);font-size:16px;line-height:1.8}.primary-btn,.generate-btn{display:inline-flex;align-items:center;justify-content:space-between;gap:25px;background:linear-gradient(110deg,#9475ff,#6c8cff);color:white;border:0;border-radius:11px;padding:16px 22px;font-weight:700;cursor:pointer;box-shadow:0 12px 40px #8066ff35;transition:.2s}.primary-btn{margin-top:30px}.primary-btn:hover,.generate-btn:hover{transform:translateY(-2px);filter:brightness(1.1)}.hero-note{margin-top:22px;color:#777f96;font-size:11px}.orb{position:absolute;border-radius:50%;filter:blur(85px);opacity:.17;pointer-events:none}.orb-one{width:280px;height:280px;background:#7657ff;left:5%;top:20%}.orb-two{width:250px;height:250px;background:#28b9c6;right:7%;top:28%}.workspace,.features,.how{max-width:1120px;margin:0 auto;padding:75px 28px}.workspace{border-top:1px solid #ffffff0c}.section-heading,.results-top{display:flex;justify-content:space-between;align-items:end;margin-bottom:25px}.section-heading h2,.features h2,.how h2{font:600 34px 'Space Grotesk';margin:10px 0}.live-tag{font-size:11px;color:#a7b0c4;background:#171d2a;border:1px solid var(--line);padding:9px 12px;border-radius:30px}.live-tag i{width:6px;height:6px}.studio-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.panel,.result-card,.feature-card{background:linear-gradient(145deg,#141a29,#101421);border:1px solid var(--line);border-radius:17px}.form-panel{padding:26px}.form-panel label,.auth-card label{display:block;font-size:10px;letter-spacing:1px;color:#8e97ad;font-weight:700;margin:19px 0 10px}.form-panel label:first-child{margin-top:0}.form-panel label span{color:#e7e9f2;font-size:13px;letter-spacing:0;margin-left:8px}.form-panel select,.form-panel textarea,.auth-card input{width:100%;background:#0b0f1a;border:1px solid #2a3145;border-radius:9px;color:#e8eaf4;padding:13px 14px;font:13px 'DM Sans';outline:none}.form-panel select:focus,.form-panel textarea:focus,.auth-card input:focus{border-color:#947bff}.form-panel textarea{height:108px;resize:vertical;line-height:1.6}.counter{display:flex;justify-content:space-between;color:#778096;font-size:10px;margin-top:7px}.two-fields{display:grid;grid-template-columns:1fr 1fr;gap:14px}.length-options{display:flex;gap:8px}.length{flex:1;padding:10px 5px;border:1px solid #2a3145;border-radius:8px;background:#0b0f1a;color:#9ca4b8;font-size:11px;cursor:pointer}.length.active{border-color:#9b7cff;color:#c8baff;background:#9b7cff17}.generate-btn{width:100%;margin-top:23px;font-size:13px}.microcopy{text-align:center;color:#707990;font-size:10px;margin:12px 0 0}.results-column{min-width:0}.results-top h3{font:600 23px 'Space Grotesk';margin:7px 0}.results-top>span{font-size:10px;color:#7f899f}.results-empty{min-height:440px;border:1px dashed #30374a;border-radius:17px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:35px;color:#858da2}.empty-icon{font-size:42px;color:#9b7cff;background:#9b7cff15;border-radius:18px;padding:15px 22px}.results-empty h3{font:600 18px 'Space Grotesk';color:#e5e7f0;margin:20px 0 5px}.results-empty p{font-size:12px;line-height:1.7;max-width:290px}.result-card{padding:19px;margin-bottom:12px;animation:rise .35s ease both}.result-head{display:flex;justify-content:space-between;color:#a99aff;font-size:10px;font-weight:700;letter-spacing:.8px}.result-card p{font-size:13px;line-height:1.75;color:#e1e4ef;margin:15px 0 18px}.card-actions{display:flex;gap:8px;flex-wrap:wrap}.card-actions button{border:1px solid #343b50;background:#171d2a;color:#cbd0df;border-radius:7px;padding:8px 11px;font-size:10px;cursor:pointer}.card-actions button:hover{border-color:#9b7cff;color:white}.features,.how{text-align:center;border-top:1px solid #ffffff0c}.features h2,.how h2{margin-bottom:35px}.feature-grid,.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;text-align:left}.feature-card{padding:25px}.feature-icon{width:39px;height:39px;display:grid;place-items:center;background:#9b7cff1c;color:#b4a1ff;border-radius:11px;font-size:20px}.feature-card h3,.steps h3{font:600 16px 'Space Grotesk'}.feature-card p,.steps p{font-size:12px;color:#9299ad;line-height:1.8}.steps>div{border-left:1px solid #343b50;padding:5px 22px}.steps b{color:#9b7cff;font:600 13px 'Space Grotesk'}footer{border-top:1px solid #ffffff0c;padding:35px 28px;text-align:center;color:#81899e}footer p{font-size:12px}footer small{font-size:10px}.toast{position:fixed;bottom:25px;left:50%;transform:translate(-50%,20px);opacity:0;background:#e9e7ff;color:#171326;padding:12px 18px;border-radius:9px;font-size:12px;transition:.25s;pointer-events:none}.toast.show{opacity:1;transform:translate(-50%,0)}@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}.auth-body{min-height:100vh;display:grid;place-items:center;padding:25px}.auth-brand{position:absolute;top:30px;left:5%}.auth-card{width:min(420px,100%);padding:35px;background:#121827;border:1px solid var(--line);border-radius:18px}.auth-card h1{font:600 29px 'Space Grotesk';margin:12px 0}.auth-card p,.auth-card small{font-size:12px;color:#9299ad;line-height:1.7}.auth-card label{margin-top:18px}.auth-card input{margin-top:0}.auth-card .generate-btn{margin-top:24px}.auth-card small{display:block;text-align:center;margin-top:20px}.auth-card small a{color:#b3a2ff}.auth-error{color:#ff9aab;font-size:11px;margin-top:10px}
@media(max-width:760px){.nav{padding:0 17px}.nav nav{display:none}.welcome{display:none}.hero{padding-top:85px}.hero h1{letter-spacing:-2px}.workspace,.features,.how{padding:55px 17px}.studio-grid{grid-template-columns:1fr}.results-empty{min-height:300px}.feature-grid,.steps{grid-template-columns:1fr}.section-heading{align-items:start;gap:10px;flex-direction:column}.two-fields{gap:10px}.form-panel{padding:20px}}
''',
"static/js/main.js": r'''
const $ = id => document.getElementById(id);
let selectedLength = "Medium";
const toast = message => { const el=$("toast"); el.textContent=message; el.classList.add("show"); setTimeout(()=>el.classList.remove("show"),2200); };
$("context").addEventListener("input",()=> $("count").textContent=`${$("context").value.length} / 1000`);
document.querySelectorAll(".length").forEach(btn=>btn.addEventListener("click",()=>{document.querySelectorAll(".length").forEach(x=>x.classList.remove("active"));btn.classList.add("active");selectedLength=btn.dataset.length;}));
$("generateBtn").addEventListener("click",async()=>{
 const context=$("context").value.trim(); if(context.length<3){toast("Please describe your situation first.");$("context").focus();return;}
 const btn=$("generateBtn");btn.disabled=true;btn.innerHTML="✦ Creating your responses…";
 $("resultStatus").textContent="Thinking through your context";
 $("results").className="results-empty";$("results").innerHTML='<div class="empty-icon">✧</div><h3>Finding the right words…</h3><p>Shaping three response options around your context.</p>';
 try{
  const res=await fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({situation:$("situation").value,context,tone:$("tone").value,language:$("language").value,length:selectedLength})});
  const data=await res.json();if(!res.ok)throw new Error(data.error||"Could not generate responses.");
  $("results").className="";$("results").innerHTML="";
  data.responses.forEach(item=>{
   const card=document.createElement("article");card.className="result-card";
   const head=document.createElement("div");head.className="result-head";head.textContent=item.label;
   const p=document.createElement("p");p.textContent=item.text;
   const actions=document.createElement("div");actions.className="card-actions";
   const copy=document.createElement("button");copy.textContent="▣ Copy";copy.onclick=async()=>{await navigator.clipboard.writeText(item.text);toast("Copied to clipboard");};
   const download=document.createElement("button");download.textContent="↓ Download";download.onclick=()=>{const a=document.createElement("a");a.href="/download?text="+encodeURIComponent(item.text);a.download="excuseiq-response.txt";a.click();};
   const fav=document.createElement("button");fav.textContent="♡ Save";fav.onclick=async()=>{const r=await fetch("/api/favorites",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({response:item.text,situation:$("situation").value})});const d=await r.json();toast(r.ok?"Saved to favorites":(d.error||"Log in to save favorites"));};
   actions.append(copy,download,fav);card.append(head,p,actions);$("results").append(card);
  });
  $("resultStatus").textContent="3 options ready";
 }catch(e){$("results").className="results-empty";$("results").textContent=e.message;toast(e.message);}
 finally{btn.disabled=false;btn.innerHTML="✦ Generate smart responses <span>→</span>";}
});
const logout=$("logoutBtn");if(logout)logout.onclick=async()=>{await fetch("/logout",{method:"POST"});location.reload();};
''',
"requirements.txt": """Flask>=3.0,<4.0
Flask-SQLAlchemy>=3.1,<4.0
Flask-Login>=0.6,<1.0
python-dotenv>=1.0,<2.0
gunicorn>=21.2,<24.0
""",
".env.example": """SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///excuseiq.db
FLASK_DEBUG=true
""",
"Procfile": "web: gunicorn app:app\n",
"README.md": r'''
# ExcuseIQ — Intelligent Excuse Generator

A modern Python/Flask web app that creates context-aware communication drafts in English, Hindi and Hinglish. It uses an offline generation engine and does not invent emergencies or facts.

## Features
- Premium responsive interface
- Situation, context, tone, language and length controls
- Three response variations
- Copy and TXT download
- Optional account registration/login
- SQLite generation history and favorites storage
- Password hashing and ORM-backed database access

## Run locally
1. Install Python 3.11 or newer.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and set a strong `SECRET_KEY`.
6. Start: `python app.py`
7. Open http://127.0.0.1:5000

## Notes
- The app works without an external AI key. The current generator is a lightweight rule-based offline engine, not a trained language model.
- History and favorites are stored for signed-in users. The history/favorites APIs are available for future dashboard pages.
- For production, set `FLASK_DEBUG=false`, configure a strong secret key, use HTTPS, and use persistent storage. SQLite on ephemeral hosting may lose data after redeploy; use a managed database for production.
- Add CSRF protection and rate limiting before exposing account actions publicly. Do not use the development secret in production.

## Deploy on Render
Create a Python web service with build command `pip install -r requirements.txt` and start command `gunicorn app:app`. Set `SECRET_KEY` and a persistent `DATABASE_URL` appropriate to your chosen database.
''',
}
for rel, content in files.items():
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")

zip_path = Path("/mnt/data/ExcuseIQ_Project.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for p in root.rglob("*"):
        if p.is_file():
            z.write(p, p.relative_to(root.parent))
print(f"Created {len(files)} project files at {zip_path}")
