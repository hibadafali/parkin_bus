import os


class Config:
    DEBUG = True
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret")
    # Default to XAMPP MySQL; can be overridden by DATABASE_URL in the environment
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'bus_parking.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    YOLO_MODEL_PATH = os.path.join(BASE_DIR, "best.pt")


config = {
    "default": Config,
}
