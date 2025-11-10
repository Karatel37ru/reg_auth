# routes/auth.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_mail import Message
from itsdangerous import URLSafeTimedSerializer
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db, mail, login_manager
from models.user import User, Village, WORLD_SMALL_CELLS, BIG_SQUARE_SIZE, CELL_SIZE
import random

auth_bp = Blueprint("auth", __name__)

# Сериализатор
s = URLSafeTimedSerializer("BpKcIyrOvw4FjRF9Oyuw")


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        # === ПРОВЕРКИ ===
        if User.query.filter_by(username=username).first():
            flash("Логин уже занят", "danger")
            return redirect("/register")
        if User.query.filter_by(email=email).first():
            flash("Email уже используется", "danger")
            return redirect("/register")
        if len(password) < 6:
            flash("Пароль слишком короткий (минимум 6 символов)", "danger")
            return redirect("/register")

        # === ПАРОЛЬ В ОТКРЫТОМ ВИДЕ ===
        user = User(
            username=username,
            email=email,
            password=password,
            confirmed=False
        )
        db.session.add(user)
        db.session.commit()

        # === ОТПРАВКА ПИСЬМА ===
        token = s.dumps(email, salt="email-confirm")
        link = url_for("auth.confirm_email", token=token, _external=True)
        msg = Message(
            subject="Подтверждение регистрации в Империи",
            recipients=[email]
        )
        msg.body = f"""
Привет, {username}!

Добро пожаловать в Империю! Подтвердите email:

{link}

С уважением,
Командование Империи
        """

        try:
            mail.send(msg)
            print(f"Письмо отправлено: {email}")
            flash("Проверьте почту (включая спам)!", "success")
        except Exception as e:
            print("SMTP ОШИБКА:")
            print(e)
            flash("Ошибка отправки. Попробуйте позже.", "danger")

        return redirect("/login")

    return render_template("register.html")


@auth_bp.route("/confirm/<token>")
def confirm_email(token):
    try:
        email = s.loads(token, salt="email-confirm", max_age=3600)
    except Exception as e:  # ← ИСПРАВЛЕНО: except, а не excepción
        print("Токен устарел или недействителен:", e)
        flash("Ссылка недействительна или устарела", "danger")
        return redirect("/login")

    user = User.query.filter_by(email=email).first()
    if not user:
        flash("Пользователь не найден", "danger")
        return redirect("/login")

    if user.confirmed:
        flash("Email уже подтверждён", "info")
        return redirect("/login")

    user.confirmed = True

    gx = random.randint(0, WORLD_SMALL_CELLS // BIG_SQUARE_SIZE - 1)
    gy = random.randint(0, WORLD_SMALL_CELLS // BIG_SQUARE_SIZE - 1)
    center_offset = BIG_SQUARE_SIZE // 2

    user.x = (gx * BIG_SQUARE_SIZE + center_offset) * CELL_SIZE
    user.y = (gy * BIG_SQUARE_SIZE + center_offset) * CELL_SIZE

    village = Village(user_id=user.id, x=user.x, y=user.y)
    db.session.add(village)
    db.session.commit()

    flash("Email подтверждён! Добро пожаловать в Империю!", "success")
    return redirect("/login")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if not user:
            flash("Неверный логин", "danger")
            return redirect("/login")

        if user.password != password:
            flash("Неверный пароль", "danger")
            return redirect("/login")

        if not user.confirmed:
            flash("Подтвердите email! <a href='/resend' style='color:#ffd166;'>Отправить повторно</a>", "warning")
            return redirect("/login")

        login_user(user)
        return redirect("/game")

    return render_template("login.html")


@auth_bp.route("/resend")
def resend_confirmation():
    if not current_user.is_authenticated:
        flash("Войдите в аккаунт", "warning")
        return redirect("/login")

    if current_user.confirmed:
        flash("Email уже подтверждён", "info")
        return redirect("/game")

    token = s.dumps(current_user.email, salt="email-confirm")
    link = url_for("auth.confirm_email", token=token, _external=True)
    msg = Message(
        subject="Повторное подтверждение регистрации",
        recipients=[current_user.email]
    )
    msg.body = f"""
Привет, {current_user.username}!

Вы запросили повторную отправку письма.

Подтвердите email:
{link}

С уважением,
Имперцы
    """

    try:
        mail.send(msg)
        print(f"ПОВТОРНОЕ ПИСЬМО: {current_user.email}")
        flash("Письмо отправлено повторно! Проверьте почту.", "success")
    except Exception as e:
        print("SMTP ОШИБКА (resend):", e)
        flash("Ошибка отправки. Попробуйте позже.", "danger")

    return redirect("/login")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Вы вышли из аккаунта", "info")
    return redirect("/")