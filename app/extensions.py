from flask_sqlalchemy import SQLAlchemy

# Single shared SQLAlchemy instance used across the app.
# Kept in its own module to avoid circular imports between
# app/__init__.py and app/models.py.
db = SQLAlchemy()
