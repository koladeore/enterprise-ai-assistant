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
class InvalidDocumentError(Exception):
    pass


class DocumentTooLargeError(Exception):
    pass


class DocumentNotFoundError(Exception):
    pass