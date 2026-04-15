from flask import Flask
from datetime import timedelta
from hashlib import md5
import os
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_migrate import Migrate
from flask_login import LoginManager

db = SQLAlchemy()
ma = Marshmallow()
migrate = Migrate()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)

    secret_key = "XYZ-adg246ABC"
    encryptor = md5(secret_key.encode())
    app.secret_key = encryptor.digest()

    app.permanent_session_lifetime = timedelta(minutes=60)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///plant_tracker.db' #tutaj zmieniamy na postgresql bo zrobieniu bazy w pgAdmin
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config['UPLOAD_FOLDER'] = os.path.join(app.static_folder or '', 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # max 5MB

    app.debug = True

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