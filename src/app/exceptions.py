from datetime import date
from uuid import UUID


class AppError(Exception):
    status_code: int = 400


class EmailAlreadyExistsError(AppError):
    status_code = 409

    def __init__(self, email: str):
        self.email = email
        super().__init__(f"Email {email} уже зарегистрирован")


class InvalidCredentialsError(AppError):
    status_code = 401


class WorkoutNotFoundError(AppError):
    status_code = 404

    def __init__(self, workout_id: UUID):
        self.workout_id = workout_id
        super().__init__(f"Тренировка с ID {workout_id} не найдена")


class ExerciseAlreadyExistsError(AppError):
    status_code = 409

    def __init__(self, name: str, muscle_group: str):
        self.name = name
        self.muscle_group = muscle_group
        super().__init__(f"Упражнение '{name}' для группы '{muscle_group}' уже существует")


class ExerciseNotFoundError(AppError):
    status_code = 404

    def __init__(self, exercise_id: UUID):
        self.exercise_id = exercise_id
        super().__init__(f"Упражнение {exercise_id} не найдено")


class InvalidDateRangeError(AppError):
    status_code = 422

    def __init__(self, from_date: date, to_date: date):
        self.from_date = from_date
        self.to_date = to_date
        super().__init__(f"Начальная дата {from_date} не может быть позже конечной {to_date}")


class TooManyRequestError(AppError):
    status_code = 429

    def __init__(self, key: str, retry_after: int):
        self.key = key
        self.retry_after = retry_after
        super().__init__(f"Слишком много попыток. Повторите через {retry_after} секунд")
