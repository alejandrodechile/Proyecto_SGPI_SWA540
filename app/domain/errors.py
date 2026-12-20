"""Errores del dominio/aplicación. La API los traduce a códigos HTTP."""


class DomainError(Exception):
    """Error base del componente."""


class IncidentNotFoundError(DomainError):
    pass


class DuplicateIncidentError(DomainError):
    pass
