import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "yatraverse-super-secret-key-2024")
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "yatraverse.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REMEMBER_COOKIE_DURATION = 86400 * 7
    ITEMS_PER_PAGE = 10
    APP_NAME = "YatraVerse"
    APP_VERSION = "1.0.0"
