import os

def load_config():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")

    url = url.replace("postgresql://", "postgresql+psycopg2://", 1)

    return {
        "SQLALCHEMY_DATABASE_URI": url,
        "APP_ENV": os.environ.get("APP_ENV", "production"),
    }

