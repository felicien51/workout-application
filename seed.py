from datetime import date

from app import create_app
from app.extensions import db
from app.models import Exercise, Workout, WorkoutExercise

app = create_app()

with app.app_context():
    print("Clearing existing data...")
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    print("Seeding exercises...")
    push_up = Exercise(name="Push Up", category="strength", equipment="None")
    squat = Exercise(name="Squat", category="strength", equipment="None")
    running = Exercise(name="Running", category="cardio", equipment="Treadmill")
    plank = Exercise(name="Plank", category="strength", equipment="Mat")
    deadlift = Exercise(name="Deadlift", category="strength", equipment="Barbell")

    db.session.add_all([push_up, squat, running, plank, deadlift])
    db.session.commit()

    print("Seeding workouts...")
    workout_1 = Workout(date=date(2026, 7, 20), notes="Morning strength session")
    workout_2 = Workout(date=date(2026, 7, 22), notes="Cardio day")

    db.session.add_all([workout_1, workout_2])
    db.session.commit()

    print("Linking exercises to workouts...")
    links = [
        WorkoutExercise(workout=workout_1, exercise=push_up, sets=3, reps=15),
        WorkoutExercise(workout=workout_1, exercise=squat, sets=4, reps=12),
        WorkoutExercise(workout=workout_1, exercise=plank, duration_seconds=60),
        WorkoutExercise(workout=workout_2, exercise=running, duration_seconds=1800),
        WorkoutExercise(workout=workout_2, exercise=deadlift, sets=5, reps=5),
    ]
    db.session.add_all(links)
    db.session.commit()

    print("Done seeding!")
