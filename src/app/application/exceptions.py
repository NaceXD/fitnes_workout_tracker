class ApplicationError(Exception):
    pass


class EmailAlreadyExistsError(ApplicationError):
    def __init__(self, email: str):
        self.email = email
        super().__init__(f"Email {email} уже зарегистрирован")


class InvalidCredentialsError(ApplicationError):
    pass
