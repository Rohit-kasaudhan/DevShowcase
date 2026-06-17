import os
from datetime import datetime
from flask import Flask
from flask_login import LoginManager, current_user
from app.config import Config
from app.models import db, User

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize Extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Create UPLOAD_FOLDER if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
        
    # Global hook to update last_seen for online indicator
    @app.before_request
    def before_request():
        if current_user.is_authenticated:
            current_user.last_seen = datetime.utcnow()
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()
                
    # Context processor to make unread_notifications available to all templates
    @app.context_processor
    def inject_notifications():
        if current_user.is_authenticated:
            return {'unread_notifications_count': current_user.unread_notifications_count()}
        return {'unread_notifications_count': 0}
        
    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.project import project_bp
    from app.routes.main import main_bp
    from app.routes.community import community_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(community_bp)
    
    # Setup database within app context
    with app.app_context():
        try:
            # 1. Create tables if they do not exist
            db.create_all()
            print("Database tables initialized successfully.")
            
            # 2. Migration Helper: Safely add role and last_seen if tables already existed
            # but were created before the new columns were added.
            engine = db.engine
            if 'sqlite' in engine.url.drivername:
                with engine.begin() as connection:
                    # Check users table columns
                    result = connection.execute(db.text("PRAGMA table_info(users)"))
                    columns = [row[1] for row in result.fetchall()]
                    
                    if 'role' not in columns:
                        connection.execute(db.text("ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'student'"))
                        print("Migration: Added 'role' column to users table.")
                        
                    if 'last_seen' not in columns:
                        connection.execute(db.text("ALTER TABLE users ADD COLUMN last_seen DATETIME"))
                        print("Migration: Added 'last_seen' column to users table.")
            else:
                # Basic check for other DBs (MySQL)
                with engine.begin() as connection:
                    try:
                        connection.execute(db.text("SELECT role, last_seen FROM users LIMIT 1"))
                    except Exception:
                        try:
                            connection.execute(db.text("ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'student'"))
                            connection.execute(db.text("ALTER TABLE users ADD COLUMN last_seen DATETIME"))
                            print("Migration: Added role and last_seen columns to users table (MySQL).")
                        except Exception as migration_error:
                            print(f"Non-sqlite migration warning: {migration_error}")
                            
        except Exception as e:
            print(f"Error during database initialization: {e}")
            
    return app
