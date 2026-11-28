import os
import io
import uuid
from datetime import datetime, timezone
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session, send_file, current_app
from flask_login import login_user, logout_user, login_required, current_user
from backend.database import db
from backend.models import User, GenerationHistory, Favorite, AnalyticsEvent
from backend.generator import generate_responses, transform_tone, SMART_SUGGESTIONS
from backend.translator import translate_text

routes_bp = Blueprint("routes", __name__)

def utc_now():
    return datetime.now(timezone.utc)

def get_or_create_session_id():
    if "guest_id" not in session:
        session["guest_id"] = str(uuid.uuid4())
    return session["guest_id"]

# ================= PAGE ROUTES =================

@routes_bp.route("/")
def index():
    """Landing Page"""
    return render_template("index.html")

@routes_bp.route("/dashboard")
def dashboard():
    """Main ExcuseIQ Generator Studio"""
    initial_suggestions = SMART_SUGGESTIONS.get("Office / Workplace", [])
    return render_template("dashboard.html", suggestions=initial_suggestions)

@routes_bp.route("/login", methods=["GET"])
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for("routes.dashboard"))
    return render_template("login.html")

@routes_bp.route("/register", methods=["GET"])
def register_page():
    if current_user.is_authenticated:
        return redirect(url_for("routes.dashboard"))
    return render_template("register.html")

@routes_bp.route("/history")
def history_page():
    """History View"""
    return render_template("history.html")

@routes_bp.route("/favorites")
def favorites_page():
    """Saved Favorites View"""
    return render_template("favorites.html")

@routes_bp.route("/admin")
def admin_page():
    """Admin Analytics Dashboard (Protected)"""
    # Check if admin session or user is admin
    is_admin = (current_user.is_authenticated and current_user.is_admin) or session.get("is_admin_auth", False)
    if not is_admin:
        return render_template("admin_login.html")
    
    total_users = User.query.count()
    total_generations = GenerationHistory.query.count()
    total_favorites = Favorite.query.count()
    
    # Situation popularity
    situation_counts = db.session.query(
        GenerationHistory.situation, db.func.count(GenerationHistory.id)
    ).group_by(GenerationHistory.situation).order_by(db.func.count(GenerationHistory.id).desc()).limit(5).all()

    # Tone popularity
    tone_counts = db.session.query(
        GenerationHistory.tone, db.func.count(GenerationHistory.id)
    ).group_by(GenerationHistory.tone).order_by(db.func.count(GenerationHistory.id).desc()).limit(5).all()

    # Recent activity
    recent_activity = GenerationHistory.query.order_by(GenerationHistory.created_at.desc()).limit(15).all()

    stats = {
        "total_users": total_users,
        "total_generations": total_generations,
        "total_favorites": total_favorites,
        "situation_counts": situation_counts,
        "tone_counts": tone_counts,
        "recent_activity": recent_activity
    }
    return render_template("admin.html", stats=stats)


@routes_bp.route("/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json(silent=True) or request.form
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    cfg_user = current_app.config.get("ADMIN_USERNAME", "admin")
    cfg_pass = current_app.config.get("ADMIN_PASSWORD", "admin123")

    if username == cfg_user and password == cfg_pass:
        session["is_admin_auth"] = True
        return jsonify(ok=True)
    return jsonify(ok=False, error="Invalid admin credentials."), 401


@routes_bp.route("/admin/logout", methods=["POST", "GET"])
def admin_logout():
    session.pop("is_admin_auth", None)
    return redirect(url_for("routes.index"))


# ================= AUTHENTICATION APIS =================

@routes_bp.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or request.form
    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not username or len(username) < 3:
        return jsonify(ok=False, error="Username must be at least 3 characters long."), 400
    if not email or "@" not in email or "." not in email:
        return jsonify(ok=False, error="Please provide a valid email address."), 400
    if not password or len(password) < 6:
        return jsonify(ok=False, error="Password must be at least 6 characters long."), 400

    existing = User.query.filter((User.username == username) | (User.email == email)).first()
    if existing:
        return jsonify(ok=False, error="Username or email is already registered."), 409

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    login_user(user, remember=True)
    return jsonify(ok=True, user=user.to_dict())


@routes_bp.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or request.form
    email_or_username = data.get("email", "").strip()
    password = data.get("password", "")

    user = User.query.filter(
        (User.email == email_or_username.lower()) | (User.username == email_or_username)
    ).first()

    if not user or not user.check_password(password):
        return jsonify(ok=False, error="Invalid credentials. Please check your username/email and password."), 401

    login_user(user, remember=True)
    return jsonify(ok=True, user=user.to_dict())


@routes_bp.route("/api/auth/logout", methods=["POST", "GET"])
def api_logout():
    if current_user.is_authenticated:
        logout_user()
    return jsonify(ok=True)


# ================= INTELLIGENCE GENERATION APIS =================

@routes_bp.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    situation = (data.get("situation") or "Other").strip()[:80]
    context = (data.get("context") or "").strip()[:2000]
    tone = (data.get("tone") or "Polite").strip()
    language = (data.get("language") or "English").strip()
    length = (data.get("length") or "Medium").strip()
    format_type = (data.get("format_type") or "WhatsApp Message").strip()
    strength = (data.get("strength") or "Balanced").strip()

    if len(context) < 3:
        return jsonify(ok=False, error="Please describe your situation with a little more detail (at least 3 characters)."), 400

    # Call generator engine
    result = generate_responses(
        situation=situation,
        context=context,
        tone=tone,
        language=language,
        length=length,
        format_type=format_type,
        strength=strength
    )

    guest_session = get_or_create_session_id()
    user_id = current_user.id if current_user.is_authenticated else None

    # Persist in GenerationHistory
    record = GenerationHistory(
        user_id=user_id,
        session_id=guest_session,
        situation=situation,
        context=context,
        tone=tone,
        language=language,
        length=length,
        format_type=format_type,
        strength=strength,
        engine_used=result["engine_used"],
        responses=result["variations"]
    )
    db.session.add(record)

    # Log analytics
    analytics = AnalyticsEvent(
        event_type="generation",
        situation=situation,
        tone=tone,
        language=language
    )
    db.session.add(analytics)
    db.session.commit()

    return jsonify(
        ok=True,
        generation_id=record.id,
        engine_used=result["engine_used"],
        variations=result["variations"],
        meta={
            "situation": situation,
            "tone": tone,
            "language": language,
            "length": length,
            "format_type": format_type,
            "strength": strength
        }
    )


@routes_bp.route("/api/transform", methods=["POST"])
def api_transform():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    target_tone = (data.get("tone") or "Professional").strip()

    if not text:
        return jsonify(ok=False, error="Please provide text to transform."), 400

    transformed = transform_tone(text, target_tone)

    # Log analytics
    db.session.add(AnalyticsEvent(event_type="transform", tone=target_tone))
    db.session.commit()

    return jsonify(ok=True, transformed_text=transformed, tone=target_tone)


@routes_bp.route("/api/translate", methods=["POST"])
def api_translate():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    target_lang = (data.get("target_language") or "English").strip()
    source_lang = (data.get("source_language") or "English").strip()

    if not text:
        return jsonify(ok=False, error="Please provide text to translate."), 400

    translated = translate_text(text, target_lang, source_lang)

    db.session.add(AnalyticsEvent(event_type="translate", language=target_lang))
    db.session.commit()

    return jsonify(ok=True, translated_text=translated, target_language=target_lang)


@routes_bp.route("/api/suggestions/<path:situation>", methods=["GET"])
def api_suggestions(situation):
    cleaned = situation.strip()
    suggestions = SMART_SUGGESTIONS.get(cleaned, SMART_SUGGESTIONS["Other"])
    return jsonify(ok=True, situation=cleaned, suggestions=suggestions)


# ================= HISTORY & PRIVACY APIS =================

@routes_bp.route("/api/history", methods=["GET"])
def api_get_history():
    guest_session = get_or_create_session_id()
    if current_user.is_authenticated:
        query = GenerationHistory.query.filter(
            (GenerationHistory.user_id == current_user.id) | (GenerationHistory.session_id == guest_session)
        )
    else:
        query = GenerationHistory.query.filter_by(session_id=guest_session)

    # Optional filter params
    situation = request.args.get("situation")
    tone = request.args.get("tone")
    if situation and situation != "All":
        query = query.filter_by(situation=situation)
    if tone and tone != "All":
        query = query.filter_by(tone=tone)

    items = query.order_by(GenerationHistory.created_at.desc()).limit(100).all()
    return jsonify(ok=True, items=[item.to_dict() for item in items])


@routes_bp.route("/api/history/<int:item_id>", methods=["DELETE"])
def api_delete_history(item_id):
    guest_session = get_or_create_session_id()
    item = db.get_or_404(GenerationHistory, item_id)

    # Check ownership
    is_owner = (current_user.is_authenticated and item.user_id == current_user.id) or (item.session_id == guest_session)
    if not is_owner:
        return jsonify(ok=False, error="Unauthorized to delete this record."), 403

    db.session.delete(item)
    db.session.commit()
    return jsonify(ok=True, message="History record deleted.")


@routes_bp.route("/api/history/clear", methods=["POST"])
def api_clear_history():
    """Privacy Mode: Clear all history for the user or current session"""
    guest_session = get_or_create_session_id()
    if current_user.is_authenticated:
        GenerationHistory.query.filter(
            (GenerationHistory.user_id == current_user.id) | (GenerationHistory.session_id == guest_session)
        ).delete(synchronize_session=False)
    else:
        GenerationHistory.query.filter_by(session_id=guest_session).delete(synchronize_session=False)

    db.session.commit()
    return jsonify(ok=True, message="Privacy Mode: All generation history cleared successfully.")


# ================= FAVORITES APIS =================

@routes_bp.route("/api/favorites", methods=["GET"])
def api_get_favorites():
    guest_session = get_or_create_session_id()
    if current_user.is_authenticated:
        favs = Favorite.query.filter(
            (Favorite.user_id == current_user.id) | (Favorite.session_id == guest_session)
        ).order_by(Favorite.created_at.desc()).all()
    else:
        favs = Favorite.query.filter_by(session_id=guest_session).order_by(Favorite.created_at.desc()).all()

    return jsonify(ok=True, favorites=[f.to_dict() for f in favs])


@routes_bp.route("/api/favorites", methods=["POST"])
def api_add_favorite():
    data = request.get_json(silent=True) or {}
    response_text = (data.get("response_text") or "").strip()
    situation = (data.get("situation") or "General").strip()[:80]
    variation_label = (data.get("variation_label") or "Generated Response").strip()[:60]
    tone = (data.get("tone") or "").strip()
    language = (data.get("language") or "").strip()
    format_type = (data.get("format_type") or "").strip()

    if not response_text:
        return jsonify(ok=False, error="No response text provided to favorite."), 400

    guest_session = get_or_create_session_id()
    user_id = current_user.id if current_user.is_authenticated else None

    # Check for duplicate
    existing = Favorite.query.filter(
        Favorite.response_text == response_text,
        ((Favorite.user_id == user_id) if user_id else (Favorite.session_id == guest_session))
    ).first()

    if existing:
        return jsonify(ok=True, message="Already saved to favorites.", favorite=existing.to_dict())

    fav = Favorite(
        user_id=user_id,
        session_id=guest_session,
        situation=situation,
        response_text=response_text,
        variation_label=variation_label,
        tone=tone,
        language=language,
        format_type=format_type
    )
    db.session.add(fav)
    db.session.commit()

    return jsonify(ok=True, message="Saved to favorites!", favorite=fav.to_dict())


@routes_bp.route("/api/favorites/<int:item_id>", methods=["DELETE"])
def api_delete_favorite(item_id):
    guest_session = get_or_create_session_id()
    fav = db.get_or_404(Favorite, item_id)

    is_owner = (current_user.is_authenticated and fav.user_id == current_user.id) or (fav.session_id == guest_session)
    if not is_owner:
        return jsonify(ok=False, error="Unauthorized to remove this favorite."), 403

    db.session.delete(fav)
    db.session.commit()
    return jsonify(ok=True, message="Removed from favorites.")


# ================= DOWNLOAD ENDPOINT =================

@routes_bp.route("/download", methods=["GET"])
def download_response():
    text = request.args.get("text", "").strip()
    situation = request.args.get("situation", "ExcuseIQ").strip()
    tone = request.args.get("tone", "").strip()

    if not text:
        text = "No content provided."

    file_content = (
        f"====================================================\n"
        f"ExcuseIQ — Intelligent Excuse Generator\n"
        f"Situation: {situation}\n"
        f"Tone: {tone}\n"
        f"Generated At: {utc_now().strftime('%Y-%m-%d %H:%M UTC')}\n"
        f"====================================================\n\n"
        f"{text}\n\n"
        f"----------------------------------------------------\n"
        f"Generated by ExcuseIQ • Think Fast. Explain Smart.\n"
    )

    buffer = io.BytesIO(file_content.encode("utf-8"))
    filename = f"ExcuseIQ_{situation.replace(' ', '_')[:20]}.txt"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="text/plain"
    )
