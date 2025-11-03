# PDF Rendering Module - Complete Guide

## Overview

The PDF Rendering Module (`src/pdf_rendering.py`) provides professional PDF generation with unique document identifier (UID) embedding. It's designed for the Webinar-to-Ebook automation system but can be used for any HTML-to-PDF conversion needs.

## Features

### ✅ Core Capabilities

- **UID Embedding**: Unique 5-digit identifiers (00001-99999) on every page
- **Markdown Conversion**: Automatic markdown-to-HTML conversion
- **Professional Styling**: Print-optimized CSS with Georgia serif fonts
- **Page Count Estimation**: Automatic estimation before rendering
- **Metadata Tracking**: Complete file metadata with PDFFile dataclass
- **Error Handling**: Comprehensive validation and error recovery
- **Logging**: Production-ready logging at all stages

### 📄 UID Embedding Details

UIDs are embedded in two locations:

1. **Page Footer** (via CSS `@page` rule)
   - Bottom-right corner of every page
   - Small 8pt font in gray (#666)
   - Format: "Document ID: 00042"

2. **Cover Page** (via HTML)
   - Prominent 24pt display
   - Centered on cover page
   - Format: "ID: 00042"

## Installation

### Required Dependencies

```bash
# Core requirement
pip install weasyprint

# Optional: For markdown enhancement
pip install markdown2

# Optional: For PDF metadata manipulation
pip install PyPDF2
```

### WeasyPrint Version Notes

WeasyPrint 60+ has some dependency issues with pydyf. If you encounter errors:

```bash
# Use stable older version
pip install 'weasyprint<60'
```

## Quick Start

### Basic Usage

```python
from pathlib import Path
from src.pdf_rendering import PDFRenderer

# Initialize renderer
renderer = PDFRenderer()

# Create markdown content
markdown = """# My Document

## Introduction
This is the introduction.

## Chapter 1
Content goes here."""

# Convert markdown to HTML
html_content = renderer.markdown_to_html(markdown)

# Generate full HTML template with UID
full_html = renderer.generate_html_template(
    content=html_content,
    uid="00042",
    title="My Professional Document",
    doc_type="Ebook"
)

# Render to PDF
pdf_file = renderer.render_pdf(
    html=full_html,
    output_path=Path("output/document.pdf"),
    video_id="vid_123",
    file_type="ebook"
)

print(f"PDF generated: {pdf_file.file_path}")
print(f"Size: {pdf_file.get_size_mb():.2f} MB")
print(f"Pages: {pdf_file.page_count}")
```

### Convenience Function

For simpler use cases:

```python
from pathlib import Path
from src.pdf_rendering import generate_pdf_from_markdown

# One-line PDF generation
pdf = generate_pdf_from_markdown(
    markdown_content="# Title\n\nContent here...",
    output_path=Path("output.pdf"),
    video_id="vid_123",
    uid="00042",
    title="My Document",
    doc_type="Guide"
)
```

## API Reference

### PDFRenderer Class

#### `__init__()`

Initialize the PDF renderer.

```python
renderer = PDFRenderer()
```

#### `validate_uid_format(uid: str) -> bool`

Validate UID format (00001-99999).

```python
# Valid
assert renderer.validate_uid_format("00042") == True
assert renderer.validate_uid_format("99999") == True

# Invalid
assert renderer.validate_uid_format("123") == False
assert renderer.validate_uid_format("0000A") == False
```

**Parameters:**
- `uid`: String to validate

**Returns:**
- `True` if valid 5-digit format, `False` otherwise

#### `markdown_to_html(markdown: str) -> str`

Convert markdown to HTML.

**Supported Markdown:**
- H1 headers: `# Title`
- H2 headers: `## Section`
- H3 headers: `### Subsection`
- Paragraphs: Double newlines create new paragraphs

```python
markdown = """# Main Title
## Section 1
Content here.

New paragraph."""

html = renderer.markdown_to_html(markdown)
# Returns: <p><h1>Main Title</h1>...</p>
```

**Parameters:**
- `markdown`: Markdown-formatted text

**Returns:**
- HTML string with proper formatting

**Note:** This is a simplified parser. For advanced markdown features (lists, links, images), consider using `markdown2` or `mistune`.

#### `generate_html_template(content, uid, title, doc_type) -> str`

Generate complete HTML document with professional styling.

```python
html = renderer.generate_html_template(
    content="<p>Document content</p>",
    uid="00042",
    title="Marketing Guide",
    doc_type="Ebook"
)
```

**Parameters:**
- `content`: HTML content for document body
- `uid`: Unique document identifier (must be valid format)
- `title`: Document title for cover page
- `doc_type`: Type of document (Ebook, Guide, Report, etc.)

**Returns:**
- Complete HTML document with CSS styling

**Raises:**
- `ValueError`: If UID format is invalid

**Styling Features:**
- Letter-size page (8.5" x 11")
- 1-inch margins all sides
- Georgia serif font, 12pt
- Line height 1.6 for readability
- Professional color scheme
- Cover page with centered title and UID
- Page footers with UID

#### `estimate_page_count(content: str) -> int`

Estimate number of pages from content length.

```python
content = "word " * 1000
pages = renderer.estimate_page_count(content)
# Returns: 2 (1000 words ≈ 2 pages)
```

**Parameters:**
- `content`: Text content (markdown or plain text)

**Returns:**
- Estimated page count (minimum 1)

**Algorithm:**
- Uses rough estimate of 500 words per page
- Actual page count may vary based on formatting, images, etc.

#### `render_pdf(html, output_path, video_id, file_type) -> PDFFile`

Render HTML to PDF using WeasyPrint.

```python
pdf = renderer.render_pdf(
    html="<html>...</html>",
    output_path=Path("output/doc.pdf"),
    video_id="vid_123",
    file_type="ebook"
)
```

**Parameters:**
- `html`: Complete HTML document to render
- `output_path`: Path where PDF should be saved (Path object)
- `video_id`: Video identifier for metadata tracking
- `file_type`: Document type (ebook, guide, etc.)

**Returns:**
- `PDFFile` object with complete metadata

**Raises:**
- `RuntimeError`: If WeasyPrint is not installed
- `OSError`: If output directory doesn't exist
- `Exception`: For WeasyPrint rendering errors

**PDFFile Object:**
```python
@dataclass
class PDFFile:
    video_id: str
    file_path: Path
    file_type: str
    file_size_bytes: int
    page_count: int
    generation_time_seconds: float
    renderer: str
    created_at: datetime
```

#### `embed_uid_in_pdf(pdf_path, uid) -> None`

Embed UID in PDF metadata (optional enhancement).

```python
renderer.embed_uid_in_pdf(
    pdf_path=Path("output.pdf"),
    uid="00042"
)
```

**Parameters:**
- `pdf_path`: Path to existing PDF file
- `uid`: Unique document identifier

**Raises:**
- `ValueError`: If UID format is invalid
- `FileNotFoundError`: If PDF doesn't exist

**Note:** This adds metadata embedding. The UID is already visible in document content via `generate_html_template()`.

### Convenience Functions

#### `generate_pdf_from_markdown()`

High-level function for complete workflow.

```python
from src.pdf_rendering import generate_pdf_from_markdown

pdf = generate_pdf_from_markdown(
    markdown_content="# Title\n\nContent...",
    output_path=Path("output.pdf"),
    video_id="vid_123",
    uid="00042",
    title="My Document",
    doc_type="Ebook"
)
```

**Parameters:**
- `markdown_content`: Markdown text
- `output_path`: Output PDF path
- `video_id`: Video identifier
- `uid`: Document identifier (00001-99999)
- `title`: Document title
- `doc_type`: Document type (default: "Document")

**Returns:**
- `PDFFile` object with metadata

**Workflow:**
1. Converts markdown to HTML
2. Generates HTML template with UID
3. Renders PDF
4. Embeds UID in metadata
5. Returns complete metadata

## Integration with Webinar System

### Usage in Pipeline

```python
from src.pdf_rendering import PDFRenderer
from src.models.types import GeneratedContent, GeneratedPDFs

def generate_pdfs(content: GeneratedContent) -> GeneratedPDFs:
    """Generate both ebook and guide PDFs."""
    renderer = PDFRenderer()

    # Generate ebook PDF
    ebook_html = renderer.markdown_to_html(content.ebook.markdown_content)
    ebook_full_html = renderer.generate_html_template(
        content=ebook_html,
        uid=generate_uid(content.video_id, "ebook"),
        title=content.ebook.video_title,
        doc_type="Ebook"
    )
    ebook_pdf = renderer.render_pdf(
        html=ebook_full_html,
        output_path=Path(f"output/{content.video_id}_ebook.pdf"),
        video_id=content.video_id,
        file_type="ebook"
    )

    # Generate guide PDF
    guide_html = renderer.markdown_to_html(content.guide.markdown_content)
    guide_full_html = renderer.generate_html_template(
        content=guide_html,
        uid=generate_uid(content.video_id, "guide"),
        title=f"Top 10 Insights: {content.guide.video_title}",
        doc_type="Guide"
    )
    guide_pdf = renderer.render_pdf(
        html=guide_full_html,
        output_path=Path(f"output/{content.video_id}_guide.pdf"),
        video_id=content.video_id,
        file_type="guide"
    )

    return GeneratedPDFs(
        video_id=content.video_id,
        ebook_pdf=ebook_pdf,
        guide_pdf=guide_pdf
    )
```

### UID Generation Strategy

```python
def generate_uid(video_id: str, doc_type: str) -> str:
    """Generate unique UID for document."""
    # Option 1: Sequential numbering
    counter = get_next_counter()
    uid = f"{counter:05d}"  # 00001, 00002, etc.

    # Option 2: Hash-based (deterministic)
    import hashlib
    hash_input = f"{video_id}_{doc_type}"
    hash_value = int(hashlib.md5(hash_input.encode()).hexdigest()[:5], 16)
    uid = f"{hash_value % 100000:05d}"

    # Option 3: Database-assigned
    uid = database.get_next_uid()

    return uid
```

## Styling Customization

### Custom CSS

```python
def generate_custom_html_template(content, uid, title, doc_type, custom_css):
    """Generate HTML with custom styling."""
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
        {custom_css}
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
```

### Common Customizations

```css
/* Brand colors */
h1 {
    color: #FF6B6B;  /* Your brand color */
    border-bottom: 3px solid #4ECDC4;
}

/* Different fonts */
body {
    font-family: 'Arial', sans-serif;
}

/* Tighter spacing */
body {
    line-height: 1.4;
}

/* Custom page size */
@page {
    size: A4;
    margin: 2cm;
}
```

## Error Handling

### Common Errors

```python
from src.pdf_rendering import PDFRenderer

renderer = PDFRenderer()

# 1. Invalid UID format
try:
    html = renderer.generate_html_template(
        content="<p>test</p>",
        uid="123",  # Invalid!
        title="Test",
        doc_type="Ebook"
    )
except ValueError as e:
    print(f"Invalid UID: {e}")

# 2. WeasyPrint not installed
try:
    pdf = renderer.render_pdf(
        html="<html>...</html>",
        output_path=Path("output.pdf"),
        video_id="vid_123",
        file_type="ebook"
    )
except RuntimeError as e:
    print(f"WeasyPrint missing: {e}")

# 3. Output directory doesn't exist
try:
    pdf = renderer.render_pdf(
        html="<html>...</html>",
        output_path=Path("/nonexistent/dir/output.pdf"),
        video_id="vid_123",
        file_type="ebook"
    )
except OSError as e:
    print(f"Directory error: {e}")
```

### Production Error Handling

```python
import logging

logger = logging.getLogger(__name__)

def safe_render_pdf(content, uid, title, doc_type, output_path):
    """Render PDF with comprehensive error handling."""
    renderer = PDFRenderer()

    try:
        # Validate UID first
        if not renderer.validate_uid_format(uid):
            raise ValueError(f"Invalid UID format: {uid}")

        # Convert content
        html_content = renderer.markdown_to_html(content)

        # Generate template
        full_html = renderer.generate_html_template(
            content=html_content,
            uid=uid,
            title=title,
            doc_type=doc_type
        )

        # Render PDF
        pdf = renderer.render_pdf(
            html=full_html,
            output_path=output_path,
            video_id="production",
            file_type=doc_type.lower()
        )

        logger.info(f"PDF generated: {pdf.file_path}")
        return pdf

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise
    except RuntimeError as e:
        logger.error(f"Runtime error: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise
```

## Testing

### Running Tests

```bash
# Run all PDF rendering tests
pytest tests/unit/test_pdf_rendering.py -v

# Run specific test
pytest tests/unit/test_pdf_rendering.py::test_validate_uid_format_valid -v

# Run with coverage
pytest tests/unit/test_pdf_rendering.py --cov=src.pdf_rendering
```

### Test Coverage

The test suite covers:
- ✅ HTML template generation
- ✅ Markdown to HTML conversion (headers, paragraphs)
- ✅ UID format validation (valid and invalid cases)
- ✅ Page count estimation
- ✅ PDF rendering (mocked in tests)

### Writing New Tests

```python
import pytest
from src.pdf_rendering import PDFRenderer

def test_custom_functionality():
    """Test custom feature."""
    renderer = PDFRenderer()

    # Your test here
    result = renderer.some_method()

    assert result == expected_value
```

## Performance Considerations

### Optimization Tips

1. **Batch Processing**
   ```python
   # Process multiple documents
   renderer = PDFRenderer()  # Create once
   for document in documents:
       pdf = renderer.render_pdf(...)
   ```

2. **Memory Management**
   ```python
   # For large batches, process in chunks
   chunk_size = 10
   for i in range(0, len(documents), chunk_size):
       chunk = documents[i:i+chunk_size]
       for doc in chunk:
           render_document(doc)
   ```

3. **Caching**
   ```python
   # Cache HTML templates if using same styling
   from functools import lru_cache

   @lru_cache(maxsize=100)
   def get_cached_template(template_type):
       return load_template(template_type)
   ```

### Benchmarks

Typical performance (on modern hardware):

- **Small document** (1-5 pages): 0.5-1.0 seconds
- **Medium document** (10-20 pages): 1.0-2.0 seconds
- **Large document** (50+ pages): 3.0-5.0 seconds

## Troubleshooting

### WeasyPrint Installation Issues

**Problem:** WeasyPrint won't install or import fails

**Solutions:**
```bash
# macOS
brew install python3 cairo pango gdk-pixbuf libffi
pip3 install weasyprint

# Ubuntu/Debian
sudo apt-get install python3-dev python3-pip python3-cffi libcairo2 libpango-1.0-0
pip3 install weasyprint

# Use stable version if v60+ has issues
pip3 install 'weasyprint<60'
```

### PDF Generation Fails

**Problem:** `render_pdf()` throws errors

**Checklist:**
1. ✅ WeasyPrint installed? (`pip list | grep weasyprint`)
2. ✅ Output directory exists? (`output_path.parent.exists()`)
3. ✅ Valid HTML? (Test with simple HTML first)
4. ✅ UID format valid? (Use `validate_uid_format()`)
5. ✅ Permissions? (Can write to output directory)

### UID Not Appearing in PDF

**Problem:** UID not visible in generated PDF

**Check:**
1. ✅ UID passed to `generate_html_template()`
2. ✅ HTML preview shows UID (print HTML before rendering)
3. ✅ CSS `@page` rule supported by WeasyPrint version
4. ✅ Cover page includes UID display

## Best Practices

### ✅ DO

- **Validate UIDs before use:** Always call `validate_uid_format()`
- **Check file existence:** Verify output directory exists
- **Use PDFFile dataclass:** Track all metadata properly
- **Log at all stages:** Log start, progress, and completion
- **Handle errors gracefully:** Catch and log all exceptions
- **Test with real content:** Use actual webinar transcripts in tests

### ❌ DON'T

- **Don't hardcode UIDs:** Generate dynamically from database/counter
- **Don't skip validation:** Always validate UID format
- **Don't ignore errors:** Handle all exception types
- **Don't forget logging:** Log all operations for debugging
- **Don't use invalid paths:** Validate paths before rendering

## Examples

See `/Users/brentbryson/webinar-project/examples/demo_pdf_generation.py` for complete working examples.

## Support

For issues or questions:
- Check test file: `tests/unit/test_pdf_rendering.py`
- Review data models: `src/models/types.py`
- Run demo: `python3 examples/demo_pdf_generation.py`

## License

Part of the Webinar-to-Ebook automation system.
