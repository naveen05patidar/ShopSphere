class AuthServiceError(Exception):
    def __init__(self, message: str = "Auth service error") -> None:
        self.message = message
        super().__init__(self.message)


class AuthenticationError(AuthServiceError):
    pass


class InvalidTokenError(AuthServiceError):
    pass


class TokenExpiredError(InvalidTokenError):
    pass


class UserAlreadyExistsError(AuthServiceError):
    pass


class UserNotFoundError(AuthServiceError):
    pass


class AccountDisabledError(AuthServiceError):
    pass


class DatabaseOperationError(AuthServiceError):
    pass
