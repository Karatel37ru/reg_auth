# config.py
class BaseConfig:
    SECRET_KEY = "t3s-D5j-Knd-aeH"  # ← Любой, например: "my_super_game_2025"
    SQLALCHEMY_DATABASE_URI = "sqlite:///mmo_game.db"  # ← ДОЛЖНО СОВПАДАТЬ!
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # === SMTP (Mail.ru) ===
    MAIL_SERVER = "smtp.mail.ru"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = "HTGBY.BDFY.1998@mail.ru"
    # ВАЖНО: Используй ПАРОЛЬ ПРИЛОЖЕНИЯ, а не основной!gMYMqBThrM37fzu7ANye t3s-D5j-Knd-aeH
    MAIL_PASSWORD = "gMYMqBThrM37fzu7ANye"  # ← СМЕНИ!
    MAIL_DEFAULT_SENDER = ("Имперцы", "HTGBY.BDFY.1998@mail.ru")


class DevConfig(BaseConfig):
    DEBUG = True


config = {
    "dev": DevConfig
}