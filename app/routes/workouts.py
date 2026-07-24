from flask import Blueprint, request, jsonify
from marshmallow import ValidationError

from app.extensions import db
from app.models import Workout, Exercise, WorkoutExercise
from app.schemas import workout_schema, workouts_schema, workout_exercise_input_schema

workouts_bp = Blueprint("workouts", __name__, url_prefix="/workouts")


@workouts_bp.get("")
def get_workouts():
    workouts = Workout.query.all()
    return jsonify([w.to_dict() for w in workouts]), 200


@workouts_bp.get("/<int:id>")
def get_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return jsonify({"error": "Workout not found"}), 404
    return jsonify(workout.to_dict()), 200


@workouts_bp.post("")
def create_workout():
    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"errors": ["Request body must be JSON."]}), 400

    # ---- Schema-level validation ----
    try:
        data = workout_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    workout = Workout(date=data["date"], notes=data.get("notes"))

    try:
        db.session.add(workout)
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        return jsonify({"errors": [str(exc)]}), 422

    return jsonify(workout.to_dict()), 201


@workouts_bp.delete("/<int:id>")
def delete_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return jsonify({"error": "Workout not found"}), 404

    db.session.delete(workout)
    db.session.commit()
    return jsonify({}), 204


@workouts_bp.post("/<int:id>/exercises")
def add_exercise_to_workout(id):
    """Attach an existing Exercise to a Workout, with optional
    sets / reps / duration_seconds for that pairing."""
    workout = db.session.get(Workout, id)
    if not workout:
        return jsonify({"error": "Workout not found"}), 404

    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"errors": ["Request body must be JSON."]}), 400

    try:
        data = workout_exercise_input_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    exercise = db.session.get(Exercise, data["exercise_id"])
    if not exercise:
        return jsonify({"errors": ["Exercise not found."]}), 404

    workout_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        sets=data.get("sets"),
        reps=data.get("reps"),
        duration_seconds=data.get("duration_seconds"),
    )

    try:
        db.session.add(workout_exercise)
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        return jsonify({"errors": [str(exc)]}), 422

    return jsonify(workout.to_dict()), 201
