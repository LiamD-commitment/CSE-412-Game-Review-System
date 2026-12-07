# Database connection settings.
# Change these to match your own PostgreSQL setup (same as pgAdmin),
# or set them as environment variables instead of editing this file.
import os

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "game_review_system")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "postgres")

# Used by Flask to sign the login session cookie.
SECRET_KEY = os.environ.get("SECRET_KEY", "cse412-game-review-dev-key")
