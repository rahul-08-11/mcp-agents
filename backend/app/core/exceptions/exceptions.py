"""Domain-specific exceptions"""


class DomainException(Exception):
    """Base domain exception"""
    pass


class UserNotFoundError(DomainException):
    """Raised when a user is not found"""
    pass


class UserAlreadyExistsError(DomainException):
    """Raised when trying to create a user that already exists"""
    pass


class ToolNotFoundError(DomainException):
    """Raised when a tool is not found"""
    pass


class ToolAlreadyConnectedError(DomainException):
    """Raised when trying to connect a tool that's already connected"""
    pass


class AgentNotFoundError(DomainException):
    """Raised when an agent is not found"""
    pass


class AgentAccessError(DomainException):
    """Raised when user tries to access an agent they don't own"""
    pass


class InvalidCredentialsError(DomainException):
    """Raised when authentication credentials are invalid"""
    pass


class ExpiredTokenError(DomainException):
    """Raised when a token has expired"""
    pass 