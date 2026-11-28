
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_FOLDER = os.path.join(BASE_DIR, "database")

os.makedirs(DATABASE_FOLDER, exist_ok=True)

DATABASE_PATH = os.path.join(DATABASE_FOLDER, "helpdesk.db")


class Config:

    SECRET_KEY = "development-secret-key-change-later"

    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" + DATABASE_PATH.replace("\\", "/")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
