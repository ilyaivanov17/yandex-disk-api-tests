class YandexDiskAPIError(Exception):
    """Базовое исключение для ошибок API."""
    pass

class ResourceNotFoundError(YandexDiskAPIError):
    """Ресурс не найден."""
    pass

class AuthorizationError(YandexDiskAPIError):
    """Ошибка авторизации."""
    pass

class UploadError(YandexDiskAPIError):
    """Ошибка при загрузке файла."""
    pass