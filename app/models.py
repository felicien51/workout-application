from datetime import date as date_cls

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates
from sqlalchemy.ext.associationproxy import association_proxy

from app.extensions import db

VALID_CATEGORIES = {"strength", "cardio", "flexibility", "balance", "other"}


class Exercise(db.Model):
    """A reusable exercise (e.g. Push Up, Running) that can be attached
    to many different workouts."""

    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    equipment = db.Column(db.String(100), nullable=True)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )
    workouts = association_proxy("workout_exercises", "workout")

    # ---- Table constraints (>1) ----
    __table_args__ = (
        UniqueConstraint("name", name="uq_exercise_name"),
        CheckConstraint("length(name) >= 2", name="ck_exercise_name_length"),
    )

    # ---- Model validations (>1) ----
    @validates("name")
    def validate_name(self, key, value):
        if not value or not value.strip():
            raise ValueError("Exercise name cannot be empty.")
        if len(value.strip()) < 2:
            raise ValueError("Exercise name must be at least 2 characters long.")
        return value.strip()

    @validates("category")
    def validate_category(self, key, value):
        if not value or value.lower() not in VALID_CATEGORIES:
            raise ValueError(
                f"Category must be one of: {', '.join(sorted(VALID_CATEGORIES))}."
            )
        return value.lower()
    
    @validates("equipment")
    def validate_equipment(self, key, value):
        if value is not None:
            value = value.strip()
            if len(value) > 100:
                raise ValueError("Equipment description must be 100 characters or fewer.")
        return value

    def to_dict(self, include_workout_exercises=False):
        data = {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "equipment": self.equipment,
        }
        if include_workout_exercises:
            data["workout_exercises"] = [
                we.to_dict(include_exercise=False) for we in self.workout_exercises
            ]
        return data

    def __repr__(self):
        return f"<Exercise {self.id} {self.name}>"


class Workout(db.Model):
    """A single workout session made up of one or more exercises."""

    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date_cls.today)
    notes = db.Column(db.String(255), nullable=True)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    exercises = association_proxy("workout_exercises", "exercise")

    # ---- Model validations (>1) ----
    @validates("notes")
    def validate_notes(self, key, value):
        if value and len(value) > 255:
            raise ValueError("Notes must be 255 characters or fewer.")
        return value

    @validates("date")
    def validate_date(self, key, value):
        if value is None:
            raise ValueError("Workout date is required.")
        return value

    def to_dict(self, include_exercises=True):
        data = {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "notes": self.notes,
        }
        if include_exercises:
            data["exercises"] = [
                we.to_dict(include_exercise=True) for we in self.workout_exercises
            ]
        return data

    def __repr__(self):
        return f"<Workout {self.id} {self.date}>"
    
    


class WorkoutExercise(db.Model):
    """Join table linking a Workout to an Exercise, carrying the
    per-workout details (sets/reps/duration) for that exercise."""

    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)
    sets = db.Column(db.Integer, nullable=True)
    reps = db.Column(db.Integer, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)

    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    # ---- Table constraints (>1) ----
    __table_args__ = (
        CheckConstraint("sets IS NULL OR sets > 0", name="ck_sets_positive"),
        CheckConstraint("reps IS NULL OR reps > 0", name="ck_reps_positive"),
        CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds > 0",
            name="ck_duration_positive",
        ),
    )

    # ---- Model validations (>1) ----
    @validates("sets", "reps", "duration_seconds")
    def validate_positive(self, key, value):
        if value is not None and value <= 0:
            raise ValueError(f"{key} must be a positive integer.")
        return value

    def to_dict(self, include_exercise=True):
        data = {
            "id": self.id,
            "workout_id": self.workout_id,
            "exercise_id": self.exercise_id,
            "sets": self.sets,
            "reps": self.reps,
            "duration_seconds": self.duration_seconds,
        }
        if include_exercise and self.exercise:
            data["exercise"] = self.exercise.to_dict()
        return data

    def __repr__(self):
        return f"<WorkoutExercise workout={self.workout_id} exercise={self.exercise_id}>"
