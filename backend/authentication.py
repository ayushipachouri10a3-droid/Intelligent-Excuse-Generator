from flask_login import LoginManager
from backend.models import User
from backend.database import db

login_manager = LoginManager()
login_manager.login_view = "routes.login_page"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "info"

@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except Exception:
        return None
