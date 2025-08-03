import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_babel import Babel
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///clinic.db")
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }
    app.config["LANGUAGES"] = {
        'en': 'English',
        'ar': 'العربية'
    }
    app.config["BABEL_DEFAULT_LOCALE"] = 'en'
    app.config["BABEL_DEFAULT_TIMEZONE"] = 'UTC'
    
    # Middleware for proxy support
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Initialize extensions
    db.init_app(app)
    babel = Babel(app)
    
    # Configure locale selector
    def get_locale():
        from flask import request, session
        # Check if language is set in session
        if 'language' in session:
            return session['language']
        # Check Accept-Language header
        return request.accept_languages.best_match(app.config['LANGUAGES'].keys()) or 'en'
    
    babel.init_app(app, locale_selector=get_locale)
    
    # Make functions available in templates
    from datetime import datetime
    app.jinja_env.globals['get_locale'] = get_locale
    app.jinja_env.globals['moment'] = lambda: datetime
    
    # Import models and routes
    with app.app_context():
        import models
        import routes
        import auth
        
        # Register blueprints
        app.register_blueprint(routes.main)
        app.register_blueprint(auth.auth_bp)
        
        # Create tables
        db.create_all()
        
        # Seed data if needed
        if not models.Service.query.first():
            from seed_data import seed_database
            seed_database()
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
