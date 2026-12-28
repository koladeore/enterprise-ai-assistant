class AIProviderError(Exception):
    pass

class UnsupportedProviderError(Exception):
    pass

class UserAlreadyExistsError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass

class InvalidRefreshTokenError(Exception):
    pass
class ConversationNotFoundError(Exception):
    pass