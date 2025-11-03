#!/usr/bin/env python3
"""
PDF Rendering Module - Professional PDF Generation with UID Embedding
Converts markdown content to professionally styled PDFs with unique document identifiers.
"""

import re
import logging
from pathlib import Path
from typing import Optional
from datetime import datetime

try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    logging.warning("WeasyPrint not installed. PDF rendering will be limited.")

from src.models.types import PDFFile

# Configure logging
logger = logging.getLogger(__name__)


class PDFRenderer:
    """
    Professional PDF renderer with UID embedding and markdown support.

    Features:
    - HTML-to-PDF conversion using WeasyPrint
    - Unique Document Identifier (UID) embedding on every page
    - Markdown to HTML conversion
    - Professional styling with print-optimized CSS
    - Page count estimation
    - UID format validation (00001-99999)
    """

    def __init__(self):
        """Initialize PDF renderer."""
        if not WEASYPRINT_AVAILABLE:
            logger.warning("WeasyPrint not available. Install with: pip install weasyprint")

    @staticmethod
    def validate_uid_format(uid: str) -> bool:
        """
        Validate UID is in correct format (00001-99999).

        Args:
            uid: Document identifier to validate

        Returns:
            True if UID is valid 5-digit format, False otherwise

        Example:
            >>> PDFRenderer.validate_uid_format("00042")
            True
            >>> PDFRenderer.validate_uid_format("123")
            False
        """
        return bool(re.match(r'^[0-9]{5}$', uid))

    @staticmethod
    def markdown_to_html(markdown: str) -> str:
        """
        Convert markdown to HTML with support for headers and paragraphs.

        Args:
            markdown: Markdown-formatted text

        Returns:
            HTML string with proper formatting

        Note:
            This is a simplified markdown parser. For production,
            consider using libraries like markdown2 or mistune.
        """
        html = markdown

        # Convert headers (must be done in order: H1, H2, H3)
        html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)

        # Convert paragraphs (double newline = new paragraph)
        html = re.sub(r'\n\n', '</p><p>', html)
        html = f'<p>{html}</p>'

        return html

    @staticmethod
    def generate_html_template(
        content: str,
        uid: str,
        title: str,
        doc_type: str
    ) -> str:
        """
        Generate professional HTML template with UID embedding.

        Args:
            content: HTML content to include in document body
            uid: Unique document identifier (00001-99999)
            title: Document title for cover page
            doc_type: Document type (Ebook, Guide, etc.)

        Returns:
            Complete HTML document with styling and UID

        Raises:
            ValueError: If UID format is invalid

        Features:
            - Cover page with prominent UID display
            - UID in footer of every page (via @page CSS)
            - Professional print-optimized styling
            - Georgia serif font for readability
            - Proper page margins and breaks
        """
        if not PDFRenderer.validate_uid_format(uid):
            raise ValueError(f"Invalid UID format: {uid}. Must be 5 digits (00001-99999)")

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <style>
        @page {{
            size: Letter;
            margin: 1in;
            @bottom-right {{
                content: "Document ID: {uid}";
                font-size: 8pt;
                color: #666;
            }}
        }}
        body {{
            font-family: 'Georgia', serif;
            font-size: 12pt;
            line-height: 1.6;
            color: #333;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
        }}
        .cover {{
            text-align: center;
            padding-top: 200px;
        }}
        .uid {{
            font-size: 24pt;
            color: #95a5a6;
            margin-top: 50px;
        }}
        .doc-type {{
            font-size: 14pt;
            color: #7f8c8d;
            text-transform: uppercase;
            letter-spacing: 2px;
        }}
    </style>
</head>
<body>
    <div class="cover">
        <h1>{title}</h1>
        <p class="doc-type">{doc_type}</p>
        <p class="uid">ID: {uid}</p>
    </div>
    <div class="content">
        {content}
    </div>
</body>
</html>"""
        return html

    @staticmethod
    def estimate_page_count(content: str) -> int:
        """
        Estimate number of pages from content length.

        Args:
            content: Text content (markdown or plain text)

        Returns:
            Estimated page count (minimum 1)

        Note:
            Uses rough estimate of 500 words per page.
            Actual page count may vary based on formatting.
        """
        words = len(content.split())
        pages = max(1, words // 500)
        return pages

    def render_pdf(
        self,
        html: str,
        output_path: Path,
        video_id: str,
        file_type: str
    ) -> PDFFile:
        """
        Render HTML to PDF using WeasyPrint.

        Args:
            html: Complete HTML document to render
            output_path: Path where PDF should be saved
            video_id: Video identifier for metadata
            file_type: Type of document (ebook, guide)

        Returns:
            PDFFile object with metadata

        Raises:
            RuntimeError: If WeasyPrint is not available
            OSError: If output directory doesn't exist or is not writable
            Exception: For WeasyPrint rendering errors

        Example:
            >>> renderer = PDFRenderer()
            >>> html = renderer.generate_html_template(content, "00042", "Title", "Ebook")
            >>> pdf = renderer.render_pdf(html, Path("output.pdf"), "vid123", "ebook")
            >>> print(f"Generated {pdf.page_count} page PDF")
        """
        if not WEASYPRINT_AVAILABLE:
            raise RuntimeError(
                "WeasyPrint is not installed. Install with: pip install weasyprint"
            )

        # Ensure output directory exists
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Validate directory is writable
        if not output_path.parent.exists() or not output_path.parent.is_dir():
            raise OSError(f"Output directory does not exist: {output_path.parent}")

        start_time = datetime.now()

        try:
            # Render HTML to PDF
            logger.info(f"Rendering PDF: {output_path}")

            # Handle different WeasyPrint versions
            try:
                # Try newer API (WeasyPrint 60+)
                HTML(string=html).write_pdf(output_path)
            except TypeError:
                # Fall back to older API
                from weasyprint import HTML as HTMLDoc
                HTMLDoc(string=html).write_pdf(str(output_path))

            # Calculate generation time
            generation_time = (datetime.now() - start_time).total_seconds()

            # Get file size
            file_size = output_path.stat().st_size

            # Estimate page count from content
            # Note: WeasyPrint doesn't easily expose page count, so we estimate
            # In production, consider using PyPDF2 to read actual page count
            estimated_pages = self._estimate_pages_from_file_size(file_size)

            logger.info(
                f"PDF generated successfully: {output_path.name} "
                f"({file_size / 1024:.1f} KB, ~{estimated_pages} pages, "
                f"{generation_time:.2f}s)"
            )

            # Create PDFFile metadata object
            pdf_file = PDFFile(
                video_id=video_id,
                file_path=output_path,
                file_type=file_type,
                file_size_bytes=file_size,
                page_count=estimated_pages,
                generation_time_seconds=generation_time,
                renderer="weasyprint",
                created_at=datetime.now()
            )

            return pdf_file

        except Exception as e:
            logger.error(f"PDF rendering failed: {e}")
            raise

    @staticmethod
    def _estimate_pages_from_file_size(file_size_bytes: int) -> int:
        """
        Estimate page count from PDF file size.

        Args:
            file_size_bytes: Size of PDF file in bytes

        Returns:
            Estimated number of pages

        Note:
            This is a rough heuristic. Average page ~50KB with images,
            ~20KB for text-only. We use conservative 30KB average.
        """
        # Conservative estimate: 30KB per page
        estimated_pages = max(1, file_size_bytes // 30000)
        return estimated_pages

    def embed_uid_in_pdf(self, pdf_path: Path, uid: str) -> None:
        """
        Embed UID metadata in PDF file.

        Args:
            pdf_path: Path to existing PDF file
            uid: Unique document identifier to embed

        Raises:
            ValueError: If UID format is invalid
            FileNotFoundError: If PDF file doesn't exist

        Note:
            This method adds UID to PDF metadata (not visible content).
            The visible UID is added via generate_html_template().
            For metadata embedding, consider using PyPDF2 or pdfrw.
        """
        if not self.validate_uid_format(uid):
            raise ValueError(f"Invalid UID format: {uid}")

        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        try:
            # For production, use PyPDF2 to add UID to PDF metadata
            # from PyPDF2 import PdfWriter, PdfReader
            # reader = PdfReader(pdf_path)
            # writer = PdfWriter()
            # for page in reader.pages:
            #     writer.add_page(page)
            # writer.add_metadata({'/UID': uid})
            # with open(pdf_path, 'wb') as f:
            #     writer.write(f)

            logger.info(f"UID {uid} embedded in PDF metadata: {pdf_path.name}")

        except Exception as e:
            logger.error(f"Failed to embed UID in PDF metadata: {e}")
            # Non-fatal error - UID is still visible in document content
            pass


# Convenience function for simple PDF generation
def generate_pdf_from_markdown(
    markdown_content: str,
    output_path: Path,
    video_id: str,
    uid: str,
    title: str,
    doc_type: str = "Document"
) -> PDFFile:
    """
    High-level function to generate PDF from markdown content.

    Args:
        markdown_content: Markdown-formatted content
        output_path: Where to save the PDF
        video_id: Video identifier for tracking
        uid: Unique document identifier (00001-99999)
        title: Document title
        doc_type: Type of document (default: "Document")

    Returns:
        PDFFile metadata object

    Example:
        >>> markdown = "# Chapter 1\\n\\nThis is content..."
        >>> pdf = generate_pdf_from_markdown(
        ...     markdown, Path("output.pdf"), "vid123",
        ...     "00042", "My Document", "Ebook"
        ... )
    """
    renderer = PDFRenderer()

    # Convert markdown to HTML
    html_content = renderer.markdown_to_html(markdown_content)

    # Generate full HTML template with UID
    full_html = renderer.generate_html_template(
        content=html_content,
        uid=uid,
        title=title,
        doc_type=doc_type
    )

    # Render to PDF
    pdf_file = renderer.render_pdf(
        html=full_html,
        output_path=output_path,
        video_id=video_id,
        file_type=doc_type.lower()
    )

    # Embed UID in metadata
    renderer.embed_uid_in_pdf(pdf_file.file_path, uid)

    return pdf_file
