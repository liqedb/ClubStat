from dataclasses import dataclass


@dataclass
class CoachWorkout:
    coach_workout_id: int
    coach_id: int
    workout_id: int
