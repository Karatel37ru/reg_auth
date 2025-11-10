# app.py
from flask import Flask
from config import config
from extensions import db, login_manager, socketio, mail
from apscheduler.schedulers.background import BackgroundScheduler
from functools import partial
import logging

# === ОТКЛЮЧАЕМ ЛОГИ ===
logging.getLogger('apscheduler').setLevel(logging.ERROR)


def create_app(config_name="dev"):
    app = Flask(__name__)

    if config_name not in config:
        raise ValueError(f"Конфигурация '{config_name}' не найдена!")
    app.config.from_object(config[config_name])

    # === ИНИЦИАЛИЗАЦИЯ ===
    db.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)
    socketio.init_app(app)
    login_manager.login_view = "auth.login"

    # === BLUEPRINTS ===
    from routes.auth import auth_bp
    from routes.game import game_bp
    from routes.main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(game_bp)
    app.register_blueprint(main_bp)

    # === APSCHEDULER: ПЕРЕДАЁМ app ЧЕРЕЗ partial ===
    scheduler = BackgroundScheduler()
    try:
        from routes.game import move_armies_with_context  # ← НОВАЯ ФУНКЦИЯ
        scheduler.add_job(
            func=move_armies_with_context,
            args=(app,),  # ← ПЕРЕДАЁМ app
            trigger='interval',
            seconds=0.5,
            id='army_mover',
            name='Движение армий',
            replace_existing=True,
            max_instances=1
        )
        scheduler.start()
        app.scheduler = scheduler
        print("Планировщик армий запущен")
    except Exception as e:
        print(f"Ошибка запуска планировщика: {e}")

    # === БАЗА ===
    with app.app_context():
        db.create_all()
        print("База данных создана: mmo_game.db")

    return app


if __name__ == "__main__":
    app = create_app("dev")
    try:
        socketio.run(
            app,
            debug=True,
            host="127.0.0.1",
            port=5001,
            use_reloader=False
        )
    except (KeyboardInterrupt, SystemExit):
        print("Сервер остановлен")
        if hasattr(app, 'scheduler'):
            app.scheduler.shutdown()