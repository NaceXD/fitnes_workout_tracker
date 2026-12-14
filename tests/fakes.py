from uuid import UUID

from app.domain.entities import User, Workout, WorkoutSet


class FakeUserRepository:
    def __init__(self):
        self.users = {}

    async def get_by_email(self, email: str):
        return self.users.get(email)

    async def get_by_id(self, user_id: UUID):
        for user in self.users.values():
            if user.id == user_id:
                return user
        return None

    async def create(self, user: User):
        self.users[user.email] = user
        return user


class FakePasswordHasher:
    def hash(self, password: str):
        return f"fake_hash_{password}"

    def verify(self, plain_password: str, hashed_password: str):
        return f"fake_hash_{plain_password}" == hashed_password


class FakeTokenProvider:
    def create_access_token(self, user_id: UUID):
        return "fake_token"

    def decode_token(self, token: str):
        return {}


class FakeWorkoutRepository:
    def __init__(self):
        self.workouts = {}
        self.sets = {}

    async def create_workout(self, workout: Workout, sets: list[WorkoutSet]) -> Workout:
        self.workouts[workout.id] = workout
        self.sets[workout.id] = sets
        return workout

    async def get_all_by_user(self, user_id: UUID) -> list[Workout]:
        return [w for w in self.workouts.values() if w.user_id == user_id]

    async def get_by_id(self, workout_id: UUID, user_id: UUID) -> Workout | None:
        workout = self.workouts.get(workout_id)
        if not workout or workout.user_id != user_id:
            return None
        return workout
