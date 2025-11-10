# models/user.py
from datetime import datetime
from flask_login import UserMixin
from extensions import db

# === КОНФИГ МИРА ===
WORLD_SMALL_CELLS = 99
BIG_SQUARE_SIZE = 3
CELL_SIZE = 100  # пикселей на малую клетку


class User(UserMixin, db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    confirmed = db.Column(db.Boolean, default=False)
    faction = db.Column(db.String(50), default="Neutral")
    x = db.Column(db.Float, default=0.0)
    y = db.Column(db.Float, default=0.0)

    village = db.relationship("Village", backref="user", uselist=False)


class Village(db.Model):
    __tablename__ = "village"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True)
    wood = db.Column(db.Integer, default=1000)
    stone = db.Column(db.Integer, default=500)
    food = db.Column(db.Integer, default=800)
    gold = db.Column(db.Integer, default=200)
    houses = db.Column(db.Integer, default=1)
    farms = db.Column(db.Integer, default=1)
    quarries = db.Column(db.Integer, default=0)
    army = db.Column(db.Integer, default=50)
    last_update = db.Column(db.DateTime, default=datetime.utcnow)

    # Координаты деревни
    x = db.Column(db.Float, default=0.0)
    y = db.Column(db.Float, default=0.0)


class MovingArmy(db.Model):
    __tablename__ = "moving_army"
    id = db.Column(db.Integer, primary_key=True)
    from_user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    to_user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    army_count = db.Column(db.Integer)
    start_time = db.Column(db.DateTime)
    duration = db.Column(db.Integer)  # секунд
    end_time = db.Column(db.DateTime, nullable=True)  # ← ОТДЕЛЬНО!

    x_start = db.Column(db.Float)
    y_start = db.Column(db.Float)
    x_end = db.Column(db.Float)
    y_end = db.Column(db.Float)
    x = db.Column(db.Float)  # текущая позиция
    y = db.Column(db.Float)