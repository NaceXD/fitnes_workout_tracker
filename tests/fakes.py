import fnmatch
from collections.abc import AsyncIterator
from datetime import date
from uuid import UUID

from redis.exceptions import RedisError

from app.domain.entities import (
    Exercise,
    ExerciseProgress,
    PersonalRecord,
    ReportSummary,
    TopExercise,
    User,
    Workout,
    WorkoutSet,
)
from app.domain.ports import BlockStatus, RateLimitResult
from app.exceptions import ExerciseAlreadyExistsError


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

    async def update_workout(self, workout: Workout, sets: list[WorkoutSet]) -> Workout | None:
        existing = self.workouts.get(workout.id)
        if existing is None or existing.user_id != workout.user_id:
            return None
        self.workouts[workout.id] = workout
        self.sets[workout.id] = sets
        return workout

    async def delete_workout(self, workout_id: UUID, user_id: UUID) -> bool:
        existing = self.workouts.get(workout_id)
        if existing is None or existing.user_id != user_id:
            return False
        del self.workouts[workout_id]
        self.sets.pop(workout_id, None)
        return True


class FakeExerciseRepository:
    def __init__(self):
        self.exercises = {}
        self._by_name = {}

    async def create(self, exercise: Exercise) -> Exercise:
        key = (exercise.name.lower(), exercise.muscle_group.lower())
        if key in self._by_name:
            raise ExerciseAlreadyExistsError(name=exercise.name, muscle_group=exercise.muscle_group)
        self.exercises[exercise.id] = exercise

        self._by_name[key] = exercise.id
        return exercise

    async def get_all(self, muscle_group: str | None = None) -> list[Exercise]:
        if muscle_group is None:
            return list(self.exercises.values())
        return [
            e for e in self.exercises.values() if e.muscle_group.lower() == muscle_group.lower()
        ]

    async def get_by_id(self, exercise_id: UUID) -> Exercise | None:
        return self.exercises.get(exercise_id)

    async def get_by_name_and_group(self, name: str, muscle_group: str) -> Exercise | None:
        key = (name.lower(), muscle_group.lower())
        exercise_id = self._by_name.get(key)
        return self.exercises.get(exercise_id) if exercise_id else None


class FakeReportRepository:
    def __init__(self, summary: ReportSummary | None = None):
        self._summary = summary
        self.last_call = None
        self._records: list[PersonalRecord] = []
        self._progress: ExerciseProgress | None = None
        self._top: list[TopExercise] = []

    async def get_summary(self, user_id: UUID, from_date: date, to_date: date) -> ReportSummary:
        self.last_call = (user_id, from_date, to_date)
        if self._summary is not None:
            return self._summary
        return ReportSummary(
            from_date=from_date,
            to_date=to_date,
            workouts_count=0,
            total_volume=0.0,
            total_reps=0,
            total_sets=0,
        )

    async def get_personal_records(self, user_id: UUID) -> list[PersonalRecord]:
        return self._records

    async def get_exercise_progress(
        self, user_id: UUID, exercise_id: UUID
    ) -> ExerciseProgress | None:
        return self._progress

    async def get_top_exercises(self, user_id: UUID, limit: int) -> list[TopExercise]:
        return self._top[:limit]


class FakeRateLimiter:
    def __init__(self):
        self._result = RateLimitResult(allowed=True)
        self.calls: list[tuple[str, int, int]] = []

    async def check(self, key: str, limit: int, window_seconds: int) -> RateLimitResult:
        self.calls.append((key, limit, window_seconds))
        return self._result


class FakeBruteForceProtector:
    def __init__(self):
        self._block_status = BlockStatus(blocked=False)
        self.register_failure_calls: list[tuple[str, int, int]] = []
        self.reset_calls: list[str] = []

    async def is_blocked(self, key: str) -> BlockStatus:
        return self._block_status

    async def register_failure(self, key: str, block_after: int, block_seconds: int) -> bool:
        self.register_failure_calls.append((key, block_after, block_seconds))
        return False

    async def reset(self, key: str) -> None:
        self.reset_calls.append(key)


class BrokenRedis:
    """Redis-заглушка, все методы бросают RedisError. Для тестов fail-open/fail-closed."""

    async def incr(self, name: str) -> int:
        raise RedisError("simulated")

    async def ttl(self, name: str) -> int:
        raise RedisError("simulated")

    async def expire(self, name: str, time: int) -> bool:
        raise RedisError("simulated")

    async def exists(self, name: str) -> int:
        raise RedisError("simulated")

    async def get(self, name: str) -> str | None:
        raise RedisError("simulated")

    async def set(self, name: str, value: str, ex: int | None = None) -> bool:
        raise RedisError("simulated")

    async def delete(self, *names: str) -> int:
        raise RedisError("simulated")

    def scan_iter(self, match: str | None = None) -> AsyncIterator[str]:
        raise RedisError("simulated")


class FakeCache:
    def __init__(self):
        self._data: dict[str, str] = {}
        self.get_calls: list[str] = []
        self.set_calls: list[tuple[str, str, int]] = []
        self.delete_pattern_calls: list[str] = []

    async def get(self, key: str) -> str | None:
        self.get_calls.append(key)
        return self._data.get(key)

    async def set(self, key: str, value: str, ttl: int) -> None:
        self.set_calls.append((key, value, ttl))
        self._data[key] = value

    async def delete_pattern(self, pattern: str) -> int:
        self.delete_pattern_calls.append(pattern)
        keys_to_delete = [k for k in self._data if fnmatch.fnmatch(k, pattern)]
        for k in keys_to_delete:
            del self._data[k]
        return len(keys_to_delete)
