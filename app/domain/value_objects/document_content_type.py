
from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentContentType:

    value: str

    PDF = "application/pdf"

    def __post_init__(self):
        if self.value != self.PDF:
            raise ValueError(
                "Only PDF documents are supported"
            )

    @classmethod
    def pdf(cls):
        return cls(value=cls.PDF)
