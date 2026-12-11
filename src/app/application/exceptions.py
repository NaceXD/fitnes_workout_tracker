from uuid import UUID


class ApplicationError(Exception):
    pass


class EmailAlreadyExistsError(ApplicationError):
    def __init__(self, email: str):
        self.email = email
        super().__init__(f"Email {email} уже зарегистрирован")


class InvalidCredentialsError(ApplicationError):
    pass


class WorkoutNotFoundError(ApplicationError):
    def __init__(self, workout_id: UUID):
        self.workout = workout_id
        super().__init__(f"Тренировка с ID {workout_id} не найдена")
