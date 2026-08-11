from flask import Flask
from datetime import timedelta
import os
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_migrate import Migrate
from flask_login import LoginManager

load_dotenv()

db = SQLAlchemy()
ma = Marshmallow()
migrate = Migrate()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)

    app.secret_key = os.environ.get('SECRET_KEY')
    if not app.secret_key:
        raise RuntimeError('SECRET_KEY environment variable is not set')

    app.permanent_session_lifetime = timedelta(minutes=60)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///plant_tracker.db' #tutaj zmieniamy na postgresql bo zrobieniu bazy w pgAdmin
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config['UPLOAD_FOLDER'] = os.path.join(app.static_folder or '', 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # max 5MB

    app.debug = os.environ.get('FLASK_DEBUG') == '1'

    db.init_app(app)
    ma.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from .models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    login_manager.login_view = 'main.login'

    from .main_api import main_blueprint
    app.register_blueprint(main_blueprint)

    return app