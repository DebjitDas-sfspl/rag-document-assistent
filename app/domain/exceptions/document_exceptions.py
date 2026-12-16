from app.domain.exceptions.base import DomainException


class InvalidDocumentException(DomainException):
    pass


class DocumentNotFoundException(DomainException):
    pass


class DocumentProcessingException(DomainException):
    pass


class DuplicateDocumentException(DomainException):
    pass