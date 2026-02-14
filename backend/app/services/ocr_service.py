import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import io
from typing import Optional


class OCRService:
    """OCR service using Tesseract"""

    def extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """
        Extract text from PDF using OCR

        Args:
            pdf_bytes: PDF file content as bytes

        Returns:
            str: Extracted text
        """
        # Convert PDF to images
        images = convert_from_bytes(pdf_bytes, dpi=300)

        # Extract text from each page
        text_parts = []
        for page_num, image in enumerate(images, start=1):
            # Perform OCR with Hebrew support
            text = pytesseract.image_to_string(
                image,
                lang='eng+heb',  # English + Hebrew
                config='--psm 6'  # Assume a single uniform block of text
            )
            if text.strip():
                text_parts.append(f"=== Page {page_num} ===\n{text}\n")

        return "\n".join(text_parts)

    def extract_text_from_image(self, image_bytes: bytes) -> str:
        """
        Extract text from image using OCR

        Args:
            image_bytes: Image file content as bytes

        Returns:
            str: Extracted text
        """
        image = Image.open(io.BytesIO(image_bytes))

        # Perform OCR with Hebrew support
        text = pytesseract.image_to_string(
            image,
            lang='eng+heb',
            config='--psm 6'
        )

        return text

    def extract_text(self, file_bytes: bytes, mime_type: str) -> str:
        """
        Extract text from file based on mime type

        Args:
            file_bytes: File content as bytes
            mime_type: MIME type of the file

        Returns:
            str: Extracted text
        """
        if mime_type == "application/pdf":
            return self.extract_text_from_pdf(file_bytes)
        elif mime_type in ["image/png", "image/jpeg", "image/jpg"]:
            return self.extract_text_from_image(file_bytes)
        else:
            raise ValueError(f"Unsupported file type: {mime_type}")


# Global OCR service instance
ocr_service = OCRService()
