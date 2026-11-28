import os
from pathlib import Path
from flask import Flask
from config import Config
from backend.database import db
from backend.authentication import login_manager
from backend.routes import routes_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure instance folder exists
    instance_path = Path(app.instance_path)
    instance_path.mkdir(parents=True, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    app.register_blueprint(routes_bp)

    # Create tables automatically
    with app.app_context():
        db.create_all()

    return app

app = create_app()

if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG", "true").lower() in ("true", "1", "t")
    port = int(os.getenv("PORT", 5000))
    print(f"🚀 ExcuseIQ is running on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
