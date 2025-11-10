# models/army.py
from extensions import db
from sqlalchemy.dialects.sqlite import JSON

class Army(db.Model):
    __tablename__ = "army"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    x = db.Column(db.Float, default=0)
    y = db.Column(db.Float, default=0)
    target_x = db.Column(db.Float, nullable=True)
    target_y = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(32), default="idle")  # idle, moving, attacking
    units = db.Column(JSON, default={})  # {"swordsman": 10, "archer": 5}

    def move_to(self, x, y):
        self.target_x = x
        self.target_y = y
        self.status = "moving"
