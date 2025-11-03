#!/usr/bin/env python3
"""
AI Content Generation Module - OpenAI/Claude Integration
Generates professional ebooks and insights guides from webinar transcripts.
"""

import os
import time
import re
from typing import Optional, List, Dict
from dataclasses import dataclass

from openai import OpenAI

from src.models.types import (
    EbookContent,
    GuideContent,
    GeneratedContent,
    ContentGenerationConfig,
)


class ContentGenerationError(Exception):
    """Base exception for content generation errors"""
    pass


class APIError(ContentGenerationError):
    """API call failed"""
    pass


class ValidationError(ContentGenerationError):
    """Generated content failed validation"""
    pass


class ContentGenerator:
    """
    Generate professional ebooks and insights guides from webinar transcripts.
    Uses OpenAI GPT-4 for high-quality content generation.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        config: Optional[ContentGenerationConfig] = None
    ):
        """
        Initialize content generator.

        Args:
            api_key: OpenAI API key (uses env var if not provided)
            config: Configuration for content generation
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key required (OPENAI_API_KEY env var or api_key param)")

        self.config = config or ContentGenerationConfig()
        self.client = OpenAI(api_key=self.api_key)

    @staticmethod
    def generate_ebook_prompt(transcript: str, title: str, channel: str = "") -> str:
        """
        Generate optimized prompt for ebook creation.

        Args:
            transcript: Full webinar transcript
            title: Webinar title
            channel: Host/channel name

        Returns:
            Engineered prompt for GPT-4
        """
        # Limit transcript to first 5000 characters to fit in context
        transcript_excerpt = transcript[:5000]
        if len(transcript) > 5000:
            transcript_excerpt += "..."

        prompt = f"""Create a comprehensive ebook from this webinar transcript.

Webinar: {title}
Host: {channel}

Transcript:
{transcript_excerpt}

Requirements:
- 30-60 pages worth of content
- Professional tone
- Clear chapters (8-12 chapters)
- Executive summary
- Key takeaways section
- Actionable recommendations

Format as structured markdown with H1, H2, H3 headers."""

        return prompt

    @staticmethod
    def generate_insights_prompt(transcript: str, title: str) -> str:
        """
        Generate optimized prompt for Top-10 Insights guide.

        Args:
            transcript: Full webinar transcript
            title: Webinar title

        Returns:
            Engineered prompt for insights extraction
        """
        # Limit transcript to first 5000 characters
        transcript_excerpt = transcript[:5000]
        if len(transcript) > 5000:
            transcript_excerpt += "..."

        prompt = f"""Extract the top 10 insights from this webinar.

Webinar: {title}

Transcript:
{transcript_excerpt}

Requirements:
- Exactly 10 insights
- Each insight: 1-2 sentences
- Actionable and specific
- Ranked by importance
- Include one practical tip per insight

Format as numbered list with brief explanations."""

        return prompt

    def generate_ebook(
        self,
        transcript: str,
        title: str,
        video_id: str,
        channel: str = ""
    ) -> EbookContent:
        """
        Generate comprehensive ebook from transcript.

        Args:
            transcript: Full webinar transcript
            title: Webinar title
            video_id: Unique video identifier
            channel: Host/channel name

        Returns:
            EbookContent object with generated ebook

        Raises:
            APIError: If OpenAI API call fails
            ValidationError: If generated content fails validation
        """
        start_time = time.time()

        # Generate prompt
        prompt = self.generate_ebook_prompt(transcript, title, channel)

        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert technical writer creating professional ebooks from webinar content."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.config.temperature,
                max_tokens=self.config.ebook_max_tokens
            )

            # Extract content
            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens

        except Exception as e:
            raise APIError(f"OpenAI API call failed: {str(e)}")

        # Validate content
        if not self.validate_ebook_content(content):
            raise ValidationError(
                "Generated ebook failed validation checks. "
                "Must be at least 5000 characters with proper headers."
            )

        # Calculate metrics
        generation_time = time.time() - start_time
        word_count = len(content.split())
        estimated_pages = max(10, word_count // 300)  # ~300 words per page

        return EbookContent(
            video_id=video_id,
            video_title=title,
            markdown_content=content,
            word_count=word_count,
            estimated_pages=estimated_pages,
            model_used="gpt-4",
            tokens_used=tokens_used,
            generation_time_seconds=generation_time
        )

    def generate_insights(
        self,
        transcript: str,
        title: str,
        video_id: str
    ) -> GuideContent:
        """
        Generate Top 10 Insights guide from transcript.

        Args:
            transcript: Full webinar transcript
            title: Webinar title
            video_id: Unique video identifier

        Returns:
            GuideContent object with generated insights

        Raises:
            APIError: If OpenAI API call fails
            ValidationError: If generated content fails validation
        """
        start_time = time.time()

        # Generate prompt
        prompt = self.generate_insights_prompt(transcript, title)

        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting actionable insights from webinar content."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.config.temperature,
                max_tokens=self.config.guide_max_tokens
            )

            # Extract content
            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens

        except Exception as e:
            raise APIError(f"OpenAI API call failed: {str(e)}")

        # Validate content
        if not self.validate_insights_content(content):
            raise ValidationError(
                "Generated insights failed validation checks. "
                "Must contain 10 numbered insights."
            )

        # Parse insights into structured data
        insights = self._parse_insights(content)

        # Calculate metrics
        generation_time = time.time() - start_time
        word_count = len(content.split())

        return GuideContent(
            video_id=video_id,
            video_title=title,
            markdown_content=content,
            insights=insights,
            word_count=word_count,
            model_used="gpt-4",
            tokens_used=tokens_used,
            generation_time_seconds=generation_time
        )

    @staticmethod
    def validate_ebook_content(content: str) -> bool:
        """
        Validate ebook content meets minimum requirements.

        Args:
            content: Generated ebook markdown content

        Returns:
            True if valid, False otherwise
        """
        # Minimum length check (5000 characters)
        if len(content) < 5000:
            return False

        # Must have H1 header
        if '# ' not in content:
            return False

        # Must have at least 5 H2 sections (chapters)
        h2_count = content.count('## ')
        if h2_count < 5:
            return False

        return True

    @staticmethod
    def validate_insights_content(content: str) -> bool:
        """
        Validate insights guide meets requirements.

        Args:
            content: Generated insights markdown content

        Returns:
            True if valid, False otherwise
        """
        # Check for numbered list format (1-10)
        for i in range(1, 11):
            # Accept both "1." and "1)" formats
            if f"{i}." not in content and f"{i})" not in content:
                return False

        # Minimum length check (800 characters for 10 insights)
        if len(content) < 800:
            return False

        return True

    @staticmethod
    def extract_chapters(ebook_content: str) -> List[str]:
        """
        Extract chapter titles from ebook content.

        Args:
            ebook_content: Markdown ebook content

        Returns:
            List of chapter titles (H2 headers)
        """
        # Find all H2 headers (chapters)
        chapters = re.findall(r'^## (.+)$', ebook_content, re.MULTILINE)
        return chapters

    def _parse_insights(self, content: str) -> List[Dict[str, str]]:
        """
        Parse insights content into structured data.

        Args:
            content: Insights markdown content

        Returns:
            List of insight dictionaries with title and description
        """
        insights = []

        # Split by numbered items
        lines = content.split('\n')
        current_insight = None
        current_description = []

        for line in lines:
            # Check if line starts with a number (1-10)
            match = re.match(r'^(\d+)[.)]\s+(.+)$', line.strip())
            if match:
                # Save previous insight
                if current_insight:
                    insights.append({
                        "title": current_insight,
                        "description": '\n'.join(current_description).strip()
                    })

                # Start new insight
                number, title = match.groups()
                current_insight = title
                current_description = []
            elif current_insight and line.strip():
                # Add to current description
                current_description.append(line.strip())

        # Add last insight
        if current_insight:
            insights.append({
                "title": current_insight,
                "description": '\n'.join(current_description).strip()
            })

        return insights

    def generate_both(
        self,
        transcript: str,
        title: str,
        video_id: str,
        channel: str = ""
    ) -> GeneratedContent:
        """
        Generate both ebook and insights guide.

        Args:
            transcript: Full webinar transcript
            title: Webinar title
            video_id: Unique video identifier
            channel: Host/channel name

        Returns:
            GeneratedContent with both ebook and guide

        Raises:
            ContentGenerationError: If generation fails
        """
        # Generate ebook
        ebook = self.generate_ebook(transcript, title, video_id, channel)

        # Generate insights
        guide = self.generate_insights(transcript, title, video_id)

        # Calculate totals
        total_tokens = ebook.tokens_used + guide.tokens_used
        total_cost = self._estimate_cost(total_tokens, "gpt-4")

        return GeneratedContent(
            video_id=video_id,
            ebook=ebook,
            guide=guide,
            total_tokens_used=total_tokens,
            total_cost_usd=total_cost
        )

    @staticmethod
    def _estimate_cost(tokens: int, model: str) -> float:
        """
        Estimate cost based on token usage.

        Args:
            tokens: Total tokens used
            model: Model name

        Returns:
            Estimated cost in USD
        """
        # GPT-4 pricing (as of 2024)
        # Input: $0.03 per 1K tokens
        # Output: $0.06 per 1K tokens
        # Using average of $0.045 per 1K tokens
        if model == "gpt-4":
            return (tokens / 1000) * 0.045

        # Default estimate
        return (tokens / 1000) * 0.02


# Export main class
__all__ = ['ContentGenerator', 'ContentGenerationError', 'APIError', 'ValidationError']
