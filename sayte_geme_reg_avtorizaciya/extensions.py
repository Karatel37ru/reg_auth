from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_login import LoginManager
from flask_socketio import SocketIO

db = SQLAlchemy()
mail = Mail()
login_manager = LoginManager()
socketio = SocketIO(cors_allowed_origins="*")
