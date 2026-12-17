
from dataclasses import dataclass


@dataclass(frozen=True)
class FileSize:

    bytes: int

    def __post_init__(self):
        if isinstance(self.bytes, bool) or not isinstance(self.bytes, int):
            raise ValueError("File size must be an integer")

        if self.bytes <= 0:
            raise ValueError("File size must be greater than zero")

    @property
    def kilobytes(self) -> float:
        return self.bytes / 1024

    @property
    def megabytes(self) -> float:
        return self.bytes / (1024 * 1024)
