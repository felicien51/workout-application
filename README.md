# Workout Tracker API

## Project Description

A Flask + SQLAlchemy + Marshmallow backend API for a workout tracking
application used by personal trainers. Trainers can create workouts,
create a reusable library of exercises, and attach exercises (with
sets/reps/duration) to specific workouts.

**Models & relationships**
- `Exercise` — reusable exercise definitions (name, category, equipment).
- `Workout` — a single training session (date, notes).
- `WorkoutExercise` — join model between `Workout` and `Exercise` that
  stores the sets/reps/duration for that exercise *within that specific
  workout*, so the same exercise can be reused across many workouts with
  different parameters each time.

```
Workout 1 ----< WorkoutExercise >---- 1 Exercise
```

## Installation

1. Clone the repo and move into it:
   ```bash
   git clone <your-repo-url>
   cd workout-app
   ```
2. Install dependencies with Pipenv:
   ```bash
   pipenv install
   pipenv shell
   ```
3. Run the included database migration (migrations are already
   generated and committed to this repo):
   ```bash
   export FLASK_APP=run.py      # Windows (cmd): set FLASK_APP=run.py
   flask db upgrade
   ```
   If you ever change a model, generate a new migration instead:
   `flask db migrate -m "describe your change"` then `flask db upgrade`.
4. Seed the database with example data:
   ```bash
   python seed.py
   ```

## Running the App

```bash
export FLASK_APP=run.py
flask run -p 5555
```

The API will be available at `http://127.0.0.1:5555`.

## Endpoints

| Method | Endpoint                     | Description                                              |
|--------|-------------------------------|------------------------------------------------------------|
| GET    | `/workouts`                   | List all workouts (with their attached exercises).       |
| GET    | `/workouts/<id>`              | Get a single workout by id.                               |
| POST   | `/workouts`                   | Create a new workout. Body: `{date, notes}`.               |
| DELETE | `/workouts/<id>`              | Delete a workout (and its exercise links).                |
| POST   | `/workouts/<id>/exercises`    | Attach an existing exercise to a workout. Body: `{exercise_id, sets, reps, duration_seconds}`. |
| GET    | `/exercises`                  | List all exercises.                                        |
| GET    | `/exercises/<id>`             | Get a single exercise by id (with the workouts it's used in). |
| POST   | `/exercises`                  | Create a new exercise. Body: `{name, category, equipment}`. |
| DELETE | `/exercises/<id>`             | Delete an exercise.                                        |

All `POST` requests expect `Content-Type: application/json`. Validation
errors return HTTP `422` with an `errors` object; missing resources
return `404`.

## Validations

- **Table constraints:** unique exercise name, minimum name length,
  positive-value checks on `sets` / `reps` / `duration_seconds`.
- **Model validations:** `@validates` on `Exercise.name`,
  `Exercise.category`, `Workout.notes`, `Workout.date`, and
  `WorkoutExercise` sets/reps/duration.
- **Schema validations:** Marshmallow `Length`, `OneOf`, and `Range`
  validators on the request payloads for exercises, workouts, and
  workout-exercise links.

## Project Structure

```
workout-app/
├── run.py                # App entry point
├── seed.py                # Seed script
├── config.py               # App configuration
├── app/
│   ├── __init__.py          # App factory
│   ├── extensions.py        # Shared db instance
│   ├── models.py             # SQLAlchemy models
│   ├── schemas.py             # Marshmallow schemas
│   └── routes/
│       ├── workouts.py         # Workout endpoints
│       └── exercises.py        # Exercise endpoints
├── migrations/               # Flask-Migrate/Alembic migrations
└── Pipfile
```

## Tests

Manual verification was done via Flask's test client, exercising
every endpoint's success and validation-failure paths (see git
history / commits for the smoke-test run before submission).
