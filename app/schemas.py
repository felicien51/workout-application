from marshmallow import Schema, fields, validate

VALID_CATEGORIES = ["strength", "cardio", "flexibility", "balance", "other"]


class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100, error="Name must be 2-100 characters."),
    )
    category = fields.Str(
        required=True,
        validate=validate.OneOf(
            VALID_CATEGORIES, error="Category must be one of {choices}."
        ),
    )
    equipment = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=100),
    )


class WorkoutExerciseInputSchema(Schema):
    """Used for POST /workouts/<id>/exercises payloads."""

    exercise_id = fields.Int(required=True)
    sets = fields.Int(required=False, allow_none=True, validate=validate.Range(min=1))
    reps = fields.Int(required=False, allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(
        required=False, allow_none=True, validate=validate.Range(min=1)
    )


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    notes = fields.Str(
        required=False, allow_none=True, validate=validate.Length(max=255)
    )


exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)

workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)

workout_exercise_input_schema = WorkoutExerciseInputSchema()
