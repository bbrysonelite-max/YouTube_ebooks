"""
Unit tests for AI content generation.
Tests ebook and insights guide creation using OpenAI LLM.
"""

import pytest
from unittest.mock import Mock, patch
from typing import Optional


class ContentGenerator:
    """Generate ebook and insights from webinar transcripts."""

    @staticmethod
    def generate_ebook_prompt(transcript: str, title: str, channel: str) -> str:
        """Generate prompt for ebook creation."""
        return f"""Create a comprehensive ebook from this webinar transcript.

Webinar: {title}
Host: {channel}

Transcript:
{transcript[:5000]}...

Requirements:
- 30-60 pages worth of content
- Professional tone
- Clear chapters (8-12 chapters)
- Executive summary
- Key takeaways section
- Actionable recommendations

Format as structured markdown with H1, H2, H3 headers."""

    @staticmethod
    def generate_insights_prompt(transcript: str, title: str) -> str:
        """Generate prompt for Top-10 Insights guide."""
        return f"""Extract the top 10 insights from this webinar.

Webinar: {title}

Transcript:
{transcript[:5000]}...

Requirements:
- Exactly 10 insights
- Each insight: 1-2 sentences
- Actionable and specific
- Ranked by importance
- Include one practical tip per insight

Format as numbered list with brief explanations."""

    @staticmethod
    def validate_ebook_content(content: str) -> bool:
        """Validate ebook meets minimum requirements."""
        if len(content) < 5000:  # Minimum 5,000 characters
            return False
        if '# ' not in content:  # Must have H1 headers
            return False
        if content.count('## ') < 5:  # Must have at least 5 H2 sections
            return False
        return True

    @staticmethod
    def validate_insights_content(content: str) -> bool:
        """Validate insights guide meets requirements."""
        # Check for numbered list format
        for i in range(1, 11):
            if f"{i}." not in content and f"{i})" not in content:
                return False

        # Minimum length check (800 characters for 10 insights with descriptions)
        if len(content) < 800:
            return False

        return True

    @staticmethod
    def extract_chapters(ebook_content: str) -> list[str]:
        """Extract chapter titles from ebook."""
        import re
        # Find all H2 headers (chapters)
        chapters = re.findall(r'^## (.+)$', ebook_content, re.MULTILINE)
        return chapters


# Test Cases

def test_generate_ebook_prompt():
    """Test ebook prompt generation."""
    transcript = "This is a sample webinar transcript about marketing strategies..."
    title = "Advanced Marketing Webinar"
    channel = "Marketing Pro"

    prompt = ContentGenerator.generate_ebook_prompt(transcript, title, channel)

    assert title in prompt
    assert channel in prompt
    assert "ebook" in prompt.lower()
    assert "chapters" in prompt.lower()
    assert len(prompt) > 100


def test_generate_insights_prompt():
    """Test insights prompt generation."""
    transcript = "Today we'll discuss key marketing strategies..."
    title = "Marketing Strategies 2025"

    prompt = ContentGenerator.generate_insights_prompt(transcript, title)

    assert title in prompt
    assert "10 insights" in prompt.lower() or "top 10" in prompt.lower()
    assert len(prompt) > 100


def test_validate_ebook_too_short():
    """Test ebook validation rejects content that's too short."""
    short_content = "# Title\n## Chapter 1\nShort content"

    is_valid = ContentGenerator.validate_ebook_content(short_content)

    assert is_valid is False


def test_validate_ebook_missing_headers():
    """Test ebook validation requires proper headers."""
    no_headers = "This is just plain text " * 1000

    is_valid = ContentGenerator.validate_ebook_content(no_headers)

    assert is_valid is False


def test_validate_ebook_valid():
    """Test ebook validation accepts valid content."""
    valid_content = """# Marketing Mastery Ebook

## Executive Summary
This ebook covers essential marketing strategies...

## Chapter 1: Introduction
Marketing in the digital age requires...

## Chapter 2: Strategy Development
Developing effective strategies involves...

## Chapter 3: Implementation
Once strategies are defined...

## Chapter 4: Measurement
Tracking success requires...

## Chapter 5: Optimization
Continuous improvement through...

## Chapter 6: Conclusion
In summary, successful marketing...
""" + ("Additional content paragraph. " * 500)

    is_valid = ContentGenerator.validate_ebook_content(valid_content)

    assert is_valid is True


def test_validate_insights_missing_numbers():
    """Test insights validation requires numbered list."""
    content = "These are insights but not numbered properly."

    is_valid = ContentGenerator.validate_insights_content(content)

    assert is_valid is False


def test_validate_insights_valid():
    """Test insights validation accepts valid format."""
    valid_insights = """Top 10 Marketing Insights

1. Focus on customer retention over acquisition
   Practical tip: Implement a loyalty program

2. Leverage data analytics for decision making
   Practical tip: Use Google Analytics advanced features

3. Personalization increases conversion rates
   Practical tip: Segment your email list by behavior

4. Social proof drives purchasing decisions
   Practical tip: Display customer testimonials prominently

5. Mobile optimization is essential
   Practical tip: Use responsive design frameworks

6. Content marketing builds authority
   Practical tip: Publish weekly blog posts

7. Email marketing delivers highest ROI
   Practical tip: A/B test subject lines

8. Video content engages audiences better
   Practical tip: Create short explainer videos

9. SEO is a long-term investment
   Practical tip: Target long-tail keywords

10. Community building creates brand advocates
    Practical tip: Start a Facebook group for customers"""

    is_valid = ContentGenerator.validate_insights_content(valid_insights)

    assert is_valid is True


def test_extract_chapters():
    """Test chapter extraction from ebook content."""
    ebook = """# Marketing Ebook

## Introduction
Content here...

## Strategy
More content...

## Implementation
Even more content...

## Conclusion
Final content..."""

    chapters = ContentGenerator.extract_chapters(ebook)

    assert len(chapters) == 4
    assert "Introduction" in chapters
    assert "Strategy" in chapters
    assert "Implementation" in chapters
    assert "Conclusion" in chapters


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
