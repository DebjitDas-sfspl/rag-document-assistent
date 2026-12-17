
from abc import ABC, abstractmethod



class DocumentStorage(ABC):

    @abstractmethod
    def save(
        self,
        file_content: bytes,
        filename: str
    ) -> str:
        pass

    @abstractmethod
    def delete(self, file_path: str) -> bool:
        pass

    @abstractmethod
    def exists(self, file_path: str) -> bool:
        pass
