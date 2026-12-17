
from pypdf import PdfReader


class PDFTextExtractor:

    def extract(self, file_path: str) -> list[tuple[int, str]]:

        reader = PdfReader(file_path)

        extracted_pages = []

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            extracted_pages.append(
                (page_number, text)
            )

        return extracted_pages
