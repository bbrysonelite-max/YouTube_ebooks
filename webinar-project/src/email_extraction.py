#!/usr/bin/env python3
"""
Email Extraction Module for Webinar-to-Ebook System

Extracts and validates email addresses from YouTube video descriptions with
confidence scoring and intelligent filtering of automated/noreply addresses.

Key Features:
- Multiple regex patterns for robust email detection
- Blocklist filtering for noreply/automated emails
- Confidence scoring based on context and domain quality
- Integration with ExtractedEmail dataclass for structured results
"""

import re
from typing import Optional, List
from src.models.types import ExtractedEmail


class EmailExtractor:
    """
    Email extraction from YouTube video descriptions with validation and confidence scoring.

    This class provides multiple methods for extracting and validating email addresses
    from text, with special attention to filtering out automated/noreply addresses and
    scoring emails based on contextual clues.

    Attributes:
        EMAIL_PATTERNS: List of regex patterns for finding email addresses
        BLOCKLIST: List of keywords indicating automated/noreply emails
    """

    # Regex patterns for email extraction (ordered by specificity)
    EMAIL_PATTERNS = [
        # Standard RFC-compliant email pattern
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        # Contact-specific pattern (higher priority)
        r'contact[:\s]+([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
        # Email-specific pattern
        r'email[:\s]+([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
    ]

    # Keywords indicating automated/noreply emails (should be filtered out)
    BLOCKLIST = [
        'noreply',
        'no-reply',
        'donotreply',
        'do-not-reply',
        'bot',
        'automated',
        'no_reply',
    ]

    @classmethod
    def extract_emails(cls, text: str) -> List[str]:
        """
        Extract all potential email addresses from text.

        Uses multiple regex patterns to find email addresses, with deduplication
        to avoid returning the same email multiple times.

        Args:
            text: Text to search for email addresses (e.g., YouTube description)

        Returns:
            List of unique email addresses found in the text

        Examples:
            >>> EmailExtractor.extract_emails("Contact us at hello@example.com")
            ['hello@example.com']

            >>> EmailExtractor.extract_emails("Email: info@company.com or support@company.com")
            ['info@company.com', 'support@company.com']
        """
        if not text:
            return []

        emails = []
        for pattern in cls.EMAIL_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            emails.extend(matches)

        # Deduplicate while preserving order
        seen = set()
        unique_emails = []
        for email in emails:
            email_lower = email.lower()
            if email_lower not in seen:
                seen.add(email_lower)
                unique_emails.append(email)

        return unique_emails

    @classmethod
    def is_valid_email(cls, email: str) -> bool:
        """
        Check if email is valid and not in the blocklist.

        Validates that the email doesn't contain any keywords from the BLOCKLIST
        that indicate it's an automated/noreply address.

        Args:
            email: Email address to validate

        Returns:
            True if email is valid (not in blocklist), False otherwise

        Examples:
            >>> EmailExtractor.is_valid_email("hello@example.com")
            True

            >>> EmailExtractor.is_valid_email("noreply@example.com")
            False
        """
        if not email:
            return False

        email_lower = email.lower()
        return not any(blocked in email_lower for blocked in cls.BLOCKLIST)

    @classmethod
    def calculate_confidence(cls, email: str, text: str) -> float:
        """
        Calculate confidence score for an email extraction.

        Confidence scoring is based on:
        1. Base score: 0.5 (50%)
        2. Context keywords: +0.3 for "contact:" or "email:" nearby
        3. Domain quality: +0.1 for custom domains, -0.1 for free providers

        The maximum score is capped at 1.0 (100%).

        Args:
            email: Email address to score
            text: Original text where email was found (for context analysis)

        Returns:
            Confidence score between 0.0 and 1.0

        Examples:
            >>> text = "Contact: john@company.com for details"
            >>> EmailExtractor.calculate_confidence("john@company.com", text)
            0.8  # Base 0.5 + Contact keyword 0.3 + Custom domain 0.1

            >>> text = "Random text with john@gmail.com somewhere"
            >>> EmailExtractor.calculate_confidence("john@gmail.com", text)
            0.4  # Base 0.5 - Free email provider 0.1
        """
        if not email or not text:
            return 0.0

        score = 0.5  # Base score (50%)

        # Check for contact/email keywords nearby (strong signal)
        # Using re.escape to handle special characters in email
        if re.search(f'contact[:\\s]+{re.escape(email)}', text, re.IGNORECASE):
            score += 0.3
        if re.search(f'email[:\\s]+{re.escape(email)}', text, re.IGNORECASE):
            score += 0.3

        # Check domain quality
        # Free email providers are less likely to be business contacts
        try:
            domain = email.split('@')[1].lower()
            free_providers = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']

            if domain in free_providers:
                score -= 0.1  # Free email providers less likely to be business
            else:
                score += 0.1  # Custom domain more likely to be official contact
        except IndexError:
            # Malformed email (no @ or domain)
            pass

        # Cap at 1.0 (100%)
        return min(1.0, max(0.0, score))

    @classmethod
    def extract_best_email(cls, text: str) -> Optional[dict]:
        """
        Extract the best email with confidence score from text.

        This method:
        1. Extracts all emails from text
        2. Filters out invalid/blocklisted emails
        3. Scores each remaining email
        4. Returns the highest-scoring email with metadata

        Args:
            text: Text to search (e.g., YouTube video description)

        Returns:
            Dictionary with 'email', 'confidence', and 'source' keys,
            or None if no valid email found

        Examples:
            >>> text = "Contact our CEO directly: ceo@company.com"
            >>> result = EmailExtractor.extract_best_email(text)
            >>> result['email']
            'ceo@company.com'
            >>> result['confidence'] > 0.7
            True
        """
        if not text:
            return None

        # Extract all emails
        emails = cls.extract_emails(text)
        if not emails:
            return None

        # Filter to valid emails only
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

        # Return email with highest confidence
        best = max(scored_emails, key=lambda x: x['confidence'])
        return best

    @classmethod
    def extract_to_dataclass(cls, text: str, source: str = 'description') -> Optional[ExtractedEmail]:
        """
        Extract the best email and return as ExtractedEmail dataclass.

        This is a convenience method that wraps extract_best_email() and returns
        a properly structured ExtractedEmail object for use throughout the system.

        Args:
            text: Text to search for email
            source: Source of the text (description, about_page, etc.)

        Returns:
            ExtractedEmail object or None if no valid email found

        Examples:
            >>> result = EmailExtractor.extract_to_dataclass("Contact: hello@company.com")
            >>> result.email
            'hello@company.com'
            >>> result.is_valid()
            True
        """
        best_email = cls.extract_best_email(text)
        if not best_email:
            return None

        return ExtractedEmail(
            email=best_email['email'],
            source=source,
            confidence=best_email['confidence'],
            extraction_method='regex',
            validation_status='valid' if cls.is_valid_email(best_email['email']) else 'invalid'
        )


# Convenience functions for direct usage
def extract_email_from_description(description: str) -> Optional[ExtractedEmail]:
    """
    Extract the best email from a YouTube video description.

    This is a convenience function that wraps the EmailExtractor class
    for the common use case of extracting from video descriptions.

    Args:
        description: YouTube video description text

    Returns:
        ExtractedEmail object or None if no valid email found

    Example:
        >>> from src.email_extraction import extract_email_from_description
        >>> email = extract_email_from_description(video.description)
        >>> if email and email.is_valid():
        ...     print(f"Found email: {email.email}")
    """
    return EmailExtractor.extract_to_dataclass(description, source='description')


def extract_emails_list(text: str) -> List[str]:
    """
    Extract all emails from text as a simple list.

    Convenience function for when you need all emails without filtering or scoring.

    Args:
        text: Text to search

    Returns:
        List of email addresses found

    Example:
        >>> from src.email_extraction import extract_emails_list
        >>> emails = extract_emails_list(description)
        >>> print(f"Found {len(emails)} email(s)")
    """
    return EmailExtractor.extract_emails(text)
