# routes/game.py
from flask import Blueprint, render_template, redirect, flash, url_for
from flask_login import login_required, current_user
from extensions import db, socketio
from models.user import User, Village, MovingArmy
from datetime import datetime, timedelta
import math

game_bp = Blueprint("game", __name__)


# === ДВИЖЕНИЕ АРМИЙ С app_context ===
def move_armies_with_context(app):
    """Обновляет позиции армий каждые 0.5 сек"""
    with app.app_context():
        now = datetime.utcnow()
        active_armies = MovingArmy.query.filter(
            MovingArmy.end_time > now,
            MovingArmy.x.is_not(None)
        ).all()

        for army in active_armies:
            elapsed = (now - army.start_time).total_seconds()
            progress = min(1.0, elapsed / army.duration)

            # Интерполяция
            army.x = army.x_start + (army.x_end - army.x_start) * progress
            army.y = army.y_start + (army.y_end - army.y_start) * progress

            # === ПРИБЫТИЕ ===
            if progress >= 1.0:
                target_v = Village.query.filter_by(user_id=army.to_user_id).first()
                if not target_v:
                    db.session.delete(army)
                    db.session.commit()
                    continue

                lost = min(army.army_count, target_v.army)
                army.army_count -= lost
                target_v.army = max(0, target_v.army - lost)

                attacker = User.query.get(army.from_user_id)
                defender = User.query.get(army.to_user_id)
                if attacker and defender:
                    socketio.emit("chat", {
                        "user": "Система",
                        "msg": f"Армия {attacker.username} атаковала {defender.username}! Потери: {lost}"
                    }, broadcast=True)

                if army.army_count <= 0:
                    db.session.delete(army)
                else:
                    home_v = Village.query.filter_by(user_id=army.from_user_id).first()
                    if home_v:
                        dist = math.hypot(home_v.x - army.x, home_v.y - army.y)
                        duration = max(5, int(dist / 10))
                        army.x_start, army.x_end = army.x, home_v.x
                        army.y_start, army.y_end = army.y, home_v.y
                        army.start_time = now
                        army.duration = duration
                        army.end_time = now + timedelta(seconds=duration)
                    else:
                        db.session.delete(army)
            else:
                army.end_time = army.start_time + timedelta(seconds=army.duration)

            db.session.commit()

            socketio.emit("army_moving", {
                "id": army.id,
                "x": army.x,
                "y": army.y,
                "army_count": army.army_count,
                "progress": progress
            }, broadcast=True)


# === СТРАНИЦА ИГРЫ ===
@game_bp.route("/game")
@login_required
def game():
    v = Village.query.filter_by(user_id=current_user.id).first()

    # === КОНВЕРТИРУЕМ Village В ДИКТ (чтобы tojson работал!) ===
    village_dict = None
    if v:
        village_dict = {
            "wood": v.wood,
            "stone": v.stone,
            "food": v.food,
            "gold": v.gold,
            "houses": v.houses,
            "farms": v.farms,
            "quarries": v.quarries,
            "army": v.army,
            "x": v.x,
            "y": v.y
        }

    # === ИГРОКИ ===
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

    # === АРМИИ ===
    armies = [
        {
            "id": a.id,
            "x": a.x,
            "y": a.y,
            "army_count": a.army_count
        }
        for a in MovingArmy.query.filter(MovingArmy.x.is_not(None)).all()
    ]

    return render_template(
        "game.html",
        village=village_dict,  # ← dict, а не объект!
        players=players,
        armies=armies
    )


# === АТАКА ===
@game_bp.route("/attack/<int:target_id>")
@login_required
def attack(target_id):
    from_v = Village.query.filter_by(user_id=current_user.id).first()
    to_user = User.query.get_or_404(target_id)
    to_v = Village.query.filter_by(user_id=target_id).first()

    if not from_v or not to_v:
        flash("Цель не найдена!", "danger")
        return redirect("/game")

    if from_v.army < 10:
        flash("Нужно минимум 10 войск!", "warning")
        return redirect("/game")

    dist = math.hypot(to_v.x - from_v.x, to_v.y - from_v.y)
    duration = max(10, int(dist / 10))

    army = MovingArmy(
        from_user_id=current_user.id,
        to_user_id=target_id,
        army_count=from_v.army,
        start_time=datetime.utcnow(),
        duration=duration,
        end_time=datetime.utcnow() + timedelta(seconds=duration),
        x_start=from_v.x,
        y_start=from_v.y,
        x_end=to_v.x,
        y_end=to_v.y,
        x=from_v.x,
        y=from_v.y
    )
    db.session.add(army)
    from_v.army = 0
    db.session.commit()

    socketio.emit("army_moving", {
        "id": army.id,
        "x": army.x,
        "y": army.y,
        "x_start": army.x_start,
        "y_start": army.y_start,
        "x_end": army.x_end,
        "y_end": army.y_end,
        "duration": army.duration,
        "army_count": army.army_count,
        "progress": 0
    }, broadcast=True)

    flash(f"Армия ({army.army_count} чел.) выдвинулась!", "success")
    return redirect("/game")