from pathlib import Path
from uuid import uuid4

from app.application.ports.document_storage import DocumentStorage


class LocalDocumentStorage(DocumentStorage):

    def __init__(self, storage_directory: Path):
        self.storage_directory = storage_directory

        self.storage_directory.mkdir(
            parents=True,
            exist_ok=True
        )

    def save(self, file_content: bytes, filename: str) -> str:

        stored_filename = f"{uuid4()}.pdf"

        file_path = self.storage_directory / stored_filename

        file_path.write_bytes(file_content)

        return str(file_path)

    def delete(self, file_path: str) -> bool:

        path = Path(file_path)

        if not path.exists():
            return False

        path.unlink()

        return True

    def exists(self, file_path: str) -> bool:

        path = Path(file_path)

        return path.exists()