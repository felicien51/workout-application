from flask import Flask, jsonify
from flask_migrate import Migrate

from app.extensions import db


def create_app(config_object="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    Migrate(app, db)

    # Import models so Flask-Migrate/Alembic can detect them.
    from app import models  # noqa: F401

    from app.routes.workouts import workouts_bp
    from app.routes.exercises import exercises_bp

    app.register_blueprint(workouts_bp)
    app.register_blueprint(exercises_bp)

    @app.get("/")
    def index():
        return jsonify({"message": "Workout Tracker API is running."}), 200

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found"}), 404

    return app
