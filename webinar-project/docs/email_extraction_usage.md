# Email Extraction Module - Usage Guide

## Overview

The email extraction module (`src/email_extraction.py`) provides robust email address detection and validation from YouTube video descriptions with confidence scoring and intelligent filtering.

## Features

✅ **Multiple Regex Patterns** - Detects emails in various formats
✅ **Blocklist Filtering** - Automatically filters noreply/automated emails
✅ **Confidence Scoring** - Scores emails based on context and domain quality
✅ **Type-Safe** - Full type hints and dataclass integration
✅ **Production-Ready** - Comprehensive error handling and edge cases

## Quick Start

```python
from src.email_extraction import extract_email_from_description

# Extract from video description
description = "Contact us at hello@company.com for business inquiries"
email = extract_email_from_description(description)

if email and email.is_valid():
    print(f"Found: {email.email} (confidence: {email.confidence:.0%})")
```

## Core Classes

### EmailExtractor

The main class providing email extraction functionality.

#### Methods

##### `extract_emails(text: str) -> List[str]`
Extract all email addresses from text.

```python
from src.email_extraction import EmailExtractor

text = "Contact: info@company.com or support@company.com"
emails = EmailExtractor.extract_emails(text)
# Returns: ['info@company.com', 'support@company.com']
```

##### `is_valid_email(email: str) -> bool`
Check if email is valid (not in blocklist).

```python
EmailExtractor.is_valid_email("hello@company.com")  # True
EmailExtractor.is_valid_email("noreply@company.com")  # False
```

##### `calculate_confidence(email: str, text: str) -> float`
Calculate confidence score (0.0 to 1.0).

```python
text = "Contact: john@company.com for details"
confidence = EmailExtractor.calculate_confidence("john@company.com", text)
# Returns: 0.8 (high confidence due to "Contact:" keyword)
```

##### `extract_best_email(text: str) -> Optional[dict]`
Extract the highest-confidence email.

```python
result = EmailExtractor.extract_best_email(text)
# Returns: {'email': 'john@company.com', 'confidence': 0.8, 'source': 'description'}
```

##### `extract_to_dataclass(text: str, source: str) -> Optional[ExtractedEmail]`
Extract and return as ExtractedEmail dataclass.

```python
email_obj = EmailExtractor.extract_to_dataclass(text, source='description')
if email_obj:
    print(email_obj.email, email_obj.confidence, email_obj.validation_status)
```

## Confidence Scoring

The module calculates confidence scores based on multiple factors:

| Factor | Score Adjustment | Example |
|--------|-----------------|---------|
| Base score | +0.5 | All emails start with 50% |
| "contact:" nearby | +0.3 | "Contact: john@example.com" |
| "email:" nearby | +0.3 | "Email: john@example.com" |
| Custom domain | +0.1 | john@company.com |
| Free provider | -0.1 | john@gmail.com |

### Examples

```python
# High confidence (0.9): contact keyword + custom domain
"Contact: ceo@company.com" → 0.5 + 0.3 + 0.1 = 0.9

# Medium confidence (0.6): custom domain only
"Email us at info@company.com" → 0.5 + 0.1 = 0.6

# Lower confidence (0.4): free email provider
"Reach me at john@gmail.com" → 0.5 - 0.1 = 0.4
```

## Blocklist

The following keywords automatically filter out automated emails:

- `noreply`
- `no-reply`
- `donotreply`
- `do-not-reply`
- `bot`
- `automated`
- `no_reply`

```python
# These will be filtered out:
EmailExtractor.is_valid_email("noreply@example.com")      # False
EmailExtractor.is_valid_email("donotreply@example.com")  # False
EmailExtractor.is_valid_email("bot@example.com")          # False
```

## Integration with ExtractedEmail Dataclass

The module integrates seamlessly with the `ExtractedEmail` dataclass from `src/models/types.py`:

```python
from src.email_extraction import extract_email_from_description
from src.models.types import VideoRecord

# Extract email from video
video = VideoRecord(...)
email = extract_email_from_description(video.description)

if email and email.is_valid():
    # Store in video record
    video.extracted_email = email

    # Access properties
    print(f"Email: {email.email}")
    print(f"Confidence: {email.confidence}")
    print(f"Source: {email.source}")
    print(f"Method: {email.extraction_method}")
    print(f"Status: {email.validation_status}")
```

## Edge Cases Handled

✅ **Empty text** - Returns None/empty list
✅ **No emails found** - Returns None/empty list
✅ **Multiple emails** - Returns all, scores each
✅ **Malformed emails** - Safely handled by regex
✅ **Duplicate emails** - Automatically deduplicated
✅ **Case sensitivity** - Case-insensitive matching

## Real-World Usage Example

```python
from src.email_extraction import extract_email_from_description
from src.models.types import VideoRecord, VideoStatus

def process_video(video: VideoRecord):
    """Process a video and extract contact email."""

    # Extract email from description
    email = extract_email_from_description(video.description)

    if not email:
        print(f"No email found for video: {video.title}")
        video.status = VideoStatus.FAILED
        return False

    if not email.is_valid():
        print(f"Invalid email found: {email.email}")
        video.status = VideoStatus.FAILED
        return False

    # Check confidence threshold
    if email.confidence < 0.5:
        print(f"Low confidence email ({email.confidence:.0%}): {email.email}")
        return False

    # Store in video record
    video.extracted_email = email
    video.status = VideoStatus.EMAIL_FOUND

    print(f"✓ Found valid email: {email.email} ({email.confidence:.0%} confidence)")
    return True
```

## Testing

Run the unit tests:

```bash
python3 -m pytest tests/unit/test_email_extraction.py -v
```

All tests should pass:
- ✓ test_extract_simple_email
- ✓ test_extract_multiple_emails
- ✓ test_filter_noreply_emails
- ✓ test_filter_donotreply_emails
- ✓ test_confidence_with_contact_keyword
- ✓ test_confidence_without_keywords
- ✓ test_extract_best_email
- ✓ test_no_email_found

## Performance

- **Fast**: Regex-based extraction is efficient
- **Scalable**: Handles descriptions of any length
- **Memory-efficient**: No external dependencies required

## Error Handling

The module handles all edge cases gracefully:

```python
# Empty text
EmailExtractor.extract_emails("")  # Returns: []

# None text (safe handling)
try:
    EmailExtractor.extract_emails(None)  # Returns: []
except:
    pass  # No exception raised

# No emails in text
EmailExtractor.extract_best_email("No contact info here")  # Returns: None
```

## Next Steps

This module is ready for integration into the webinar-to-ebook pipeline:

1. ✅ **Video Scraping** → Use after fetching video descriptions
2. ✅ **Email Validation** → Check confidence before proceeding
3. ✅ **Quality Filtering** → Filter by confidence threshold
4. ✅ **Database Storage** → Store ExtractedEmail in VideoRecord
5. ✅ **Pipeline Processing** → Use validated emails for delivery

---

**Module Location**: `/Users/brentbryson/webinar-project/src/email_extraction.py`
**Tests Location**: `/Users/brentbryson/webinar-project/tests/unit/test_email_extraction.py`
**Data Models**: `/Users/brentbryson/webinar-project/src/models/types.py`
