# routes/main.py
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models.user import User

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
@login_required  # если только для авторизованных
def index():
    players = [
        {
            "id": u.id,
            "username": u.username,
            "x": u.x or 0,
            "y": u.y or 0,
            "faction": u.faction or "Империя"
        }
        for u in User.query.all()
    ]

    # Если есть деревня — передаём
    from models.user import Village
    village = Village.query.filter_by(user_id=current_user.id).first()

    return render_template(
        "index.html",
        players=players,
        village=village
    )