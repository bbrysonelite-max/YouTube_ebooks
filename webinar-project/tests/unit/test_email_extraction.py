"""
Unit tests for email extraction functionality.
Tests email discovery from YouTube descriptions with regex patterns.
"""

import pytest
import re
from typing import Optional


class EmailExtractor:
    """Email extraction from YouTube video descriptions."""

    EMAIL_PATTERNS = [
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        r'contact[:\s]+([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
        r'email[:\s]+([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
    ]

    BLOCKLIST = ['noreply', 'no-reply', 'donotreply', 'bot', 'automated']

    @classmethod
    def extract_emails(cls, text: str) -> list[str]:
        """Extract all potential email addresses from text."""
        emails = []
        for pattern in cls.EMAIL_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            emails.extend(matches)
        return list(set(emails))  # Deduplicate

    @classmethod
    def is_valid_email(cls, email: str) -> bool:
        """Check if email is valid and not in blocklist."""
        email_lower = email.lower()
        return not any(blocked in email_lower for blocked in cls.BLOCKLIST)

    @classmethod
    def calculate_confidence(cls, email: str, text: str) -> float:
        """Calculate confidence score for email extraction."""
        score = 0.5  # Base score

        # Check for contact/email keywords nearby
        if re.search(f'contact[:\\s]+{re.escape(email)}', text, re.IGNORECASE):
            score += 0.3
        if re.search(f'email[:\\s]+{re.escape(email)}', text, re.IGNORECASE):
            score += 0.3

        # Check domain quality
        domain = email.split('@')[1]
        if domain in ['gmail.com', 'yahoo.com', 'outlook.com']:
            score -= 0.1  # Free email providers less likely to be business
        else:
            score += 0.1  # Custom domain more likely

        return min(1.0, score)

    @classmethod
    def extract_best_email(cls, text: str) -> Optional[dict]:
        """Extract the best email with confidence score."""
        emails = cls.extract_emails(text)
        valid_emails = [e for e in emails if cls.is_valid_email(e)]

        if not valid_emails:
            return None

        # Score each email and return best
        scored_emails = [
            {
                'email': email,
                'confidence': cls.calculate_confidence(email, text),
                'source': 'description'
            }
            for email in valid_emails
        ]

        best = max(scored_emails, key=lambda x: x['confidence'])
        return best


# Test Cases

def test_extract_simple_email():
    """Test extraction of simple email from description."""
    text = "Contact us at contact@example.com for more information."

    emails = EmailExtractor.extract_emails(text)

    assert len(emails) == 1
    assert emails[0] == "contact@example.com"


def test_extract_multiple_emails():
    """Test extraction of multiple emails."""
    text = """
    For business inquiries: business@company.com
    For support: support@company.com
    """

    emails = EmailExtractor.extract_emails(text)

    assert len(emails) == 2
    assert "business@company.com" in emails
    assert "support@company.com" in emails


def test_filter_noreply_emails():
    """Test that noreply emails are filtered out."""
    email = "noreply@example.com"

    is_valid = EmailExtractor.is_valid_email(email)

    assert is_valid is False


def test_filter_donotreply_emails():
    """Test that do-not-reply emails are filtered."""
    email = "donotreply@example.com"

    is_valid = EmailExtractor.is_valid_email(email)

    assert is_valid is False


def test_confidence_with_contact_keyword():
    """Test higher confidence when 'contact' keyword is present."""
    text = "Contact: john@company.com for details"
    email = "john@company.com"

    confidence = EmailExtractor.calculate_confidence(email, text)

    assert confidence > 0.7  # Should have high confidence


def test_confidence_without_keywords():
    """Test lower confidence without contact keywords."""
    text = "Random text with john@company.com somewhere"
    email = "john@company.com"

    confidence = EmailExtractor.calculate_confidence(email, text)

    assert 0.4 <= confidence <= 0.7  # Medium confidence


def test_extract_best_email():
    """Test extraction of best email with confidence scoring."""
    text = """
    For general inquiries: info@company.com
    Contact our CEO directly: ceo@company.com
    """

    result = EmailExtractor.extract_best_email(text)

    assert result is not None
    assert 'email' in result
    assert 'confidence' in result
    assert result['confidence'] > 0.5
    assert '@company.com' in result['email']


def test_no_email_found():
    """Test handling when no email is found."""
    text = "This is a video description with no contact information."

    result = EmailExtractor.extract_best_email(text)

    assert result is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
