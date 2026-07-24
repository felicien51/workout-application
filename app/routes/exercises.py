from flask import Blueprint, request, jsonify
from marshmallow import ValidationError

from app.extensions import db
from app.models import Exercise
from app.schemas import exercise_schema, exercises_schema

exercises_bp = Blueprint("exercises", __name__, url_prefix="/exercises")


@exercises_bp.get("")
def get_exercises():
    category = request.args.get("category")
    query = Exercise.query
    if category:
        query = query.filter(Exercise.category == category.lower())
    exercises = query.all()
    return jsonify(exercises_schema.dump(exercises)), 200

@exercises_bp.get("/<int:id>")
def get_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return jsonify({"error": "Exercise not found"}), 404
    return jsonify(exercise.to_dict(include_workout_exercises=True)), 200


@exercises_bp.post("")
def create_exercise():
    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"errors": ["Request body must be JSON."]}), 400

    # ---- Schema-level validation ----
    try:
        data = exercise_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    exercise = Exercise(
        name=data["name"],
        category=data["category"],
        equipment=data.get("equipment"),
    )

    try:
        db.session.add(exercise)
        db.session.commit()
    except Exception as exc:  # catches model @validates ValueErrors + IntegrityError
        db.session.rollback()
        return jsonify({"errors": [str(exc)]}), 422

    return jsonify(exercise.to_dict()), 201


@exercises_bp.delete("/<int:id>")
def delete_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return jsonify({"error": "Exercise not found"}), 404

    db.session.delete(exercise)
    db.session.commit()
    return jsonify({}), 204
