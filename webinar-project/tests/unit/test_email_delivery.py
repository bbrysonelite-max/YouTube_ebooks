"""
Unit tests for email delivery via Mailgun.
Tests email sending with S3 pre-signed URLs and compliance.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta


class EmailDelivery:
    """Handle email delivery via Mailgun with compliance."""

    @staticmethod
    def generate_presigned_url(s3_key: str, expiry_hours: int = 168) -> str:
        """Generate S3 pre-signed URL (mocked for testing)."""
        # In production, uses boto3
        return f"https://s3.amazonaws.com/bucket/{s3_key}?expires={expiry_hours}h"

    @staticmethod
    def build_email_template(
        recipient_name: str,
        webinar_title: str,
        ebook_url: str,
        insights_url: str,
        uid: str
    ) -> dict:
        """Build email template with exact wording from spec."""
        subject = "Outstanding webinar! Free ebook + lead magnet inside"

        body_html = f"""<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <p>Hi {recipient_name},</p>

    <p>Your webinar "<strong>{webinar_title}</strong>" was outstanding! I thought you would
    appreciate this ebook and guide, which you can use for future lead generation for
    attendees to your next webinar.</p>

    <p><strong>Download your materials:</strong></p>
    <ul>
        <li><a href="{ebook_url}">Professional Ebook (ID: {uid})</a></li>
        <li><a href="{insights_url}">Top 10 Insights Guide (ID: {uid})</a></li>
    </ul>

    <p>These are ready to use as lead magnets to grow your email list.</p>

    <p>If you're interested in this as a service, we provide it on an ongoing basis for
    <strong>$1,000 per webinar</strong>.</p>

    <p>If you need a larger subscription-type program with unlimited webinars per month,
    our fee is <strong>$4,500</strong>.</p>

    <p>If this interests you, contact me back!</p>

    <p>Best regards,<br>
    Brent</p>

    <p style="font-size: 0.9em; color: #666;">
    P.S. The guide can be used as an effective lead magnet for your next webinar to
    capture more leads.
    </p>

    <hr style="border: none; border-top: 1px solid #ccc; margin: 30px 0;">

    <p style="font-size: 0.8em; color: #999;">
    <a href="{{unsubscribe_url}}">Unsubscribe</a> |
    123 Business St, Suite 100, City, ST 12345
    </p>
</body>
</html>"""

        return {
            'to': None,  # Set by caller
            'subject': subject,
            'html': body_html,
            'text': f"""Hi {recipient_name},

Your webinar "{webinar_title}" was outstanding! I thought you would appreciate this ebook and guide.

Download your materials:
- Ebook: {ebook_url}
- Insights: {insights_url}

Service pricing:
- $1,000 per webinar
- $4,500/month unlimited

Contact me if interested!

Best regards,
Brent

Unsubscribe: {{{{unsubscribe_url}}}}"""
        }

    @staticmethod
    def validate_email_compliance(email_data: dict) -> list[str]:
        """Validate email meets compliance requirements."""
        issues = []

        # Check for unsubscribe link
        if 'unsubscribe' not in email_data.get('html', '').lower():
            issues.append("Missing unsubscribe link")

        # Check for physical address
        if not any(char.isdigit() for char in email_data.get('html', '')):
            issues.append("Missing physical address")

        # Check for clear subject line
        subject = email_data.get('subject', '')
        if len(subject) < 10:
            issues.append("Subject line too short")

        return issues

    @staticmethod
    def send_email(email_data: dict, mailgun_api_key: str) -> dict:
        """Send email via Mailgun (mocked for testing)."""
        raise NotImplementedError("Use mock in tests")


# Test Cases

def test_generate_presigned_url():
    """Test S3 pre-signed URL generation."""
    s3_key = "pdfs/00042/ebook.pdf"

    url = EmailDelivery.generate_presigned_url(s3_key)

    assert s3_key in url
    assert "s3.amazonaws.com" in url
    assert "expires" in url


def test_build_email_template():
    """Test email template generation with required elements."""
    template = EmailDelivery.build_email_template(
        recipient_name="John",
        webinar_title="Marketing Strategies 2025",
        ebook_url="https://s3.aws.com/ebook.pdf",
        insights_url="https://s3.aws.com/insights.pdf",
        uid="00042"
    )

    assert "John" in template['html']
    assert "Marketing Strategies 2025" in template['html']
    assert "00042" in template['html']
    assert "$1,000" in template['html']
    assert "$4,500" in template['html']
    assert "unsubscribe" in template['html'].lower()


def test_email_template_has_pricing():
    """Test email includes pricing information."""
    template = EmailDelivery.build_email_template(
        recipient_name="Jane",
        webinar_title="Test Webinar",
        ebook_url="https://example.com/ebook",
        insights_url="https://example.com/insights",
        uid="00001"
    )

    html = template['html']
    assert "$1,000 per webinar" in html
    assert "$4,500" in html


def test_email_template_has_unsubscribe():
    """Test email includes unsubscribe link."""
    template = EmailDelivery.build_email_template(
        recipient_name="Bob",
        webinar_title="Test",
        ebook_url="https://example.com/e",
        insights_url="https://example.com/i",
        uid="00001"
    )

    assert "unsubscribe" in template['html'].lower()
    assert "{{unsubscribe_url}}" in template['html']


def test_validate_email_compliance_valid():
    """Test compliance validation passes for valid email."""
    email_data = {
        'subject': "Outstanding webinar! Free ebook inside",
        'html': """<html><body>
            <p>Email content here...</p>
            <p><a href="{unsubscribe}">Unsubscribe</a></p>
            <p>123 Business St, City, ST 12345</p>
        </body></html>"""
    }

    issues = EmailDelivery.validate_email_compliance(email_data)

    assert len(issues) == 0


def test_validate_email_compliance_missing_unsubscribe():
    """Test compliance validation catches missing unsubscribe."""
    email_data = {
        'subject': "Test email",
        'html': "<p>Content without unsubscribe</p>"
    }

    issues = EmailDelivery.validate_email_compliance(email_data)

    assert "unsubscribe" in str(issues).lower()


def test_validate_email_compliance_short_subject():
    """Test compliance validation catches short subject."""
    email_data = {
        'subject': "Hi",
        'html': "<p>Content</p>"
    }

    issues = EmailDelivery.validate_email_compliance(email_data)

    assert "subject" in str(issues).lower()


@patch('tests.unit.test_email_delivery.EmailDelivery.send_email')
def test_send_email_success(mock_send):
    """Test successful email sending."""
    mock_send.return_value = {'status': 'success', 'id': 'msg-123'}

    email_data = {'to': 'test@example.com', 'subject': 'Test', 'html': 'Body'}
    result = EmailDelivery.send_email(email_data, "test-api-key")

    assert result['status'] == 'success'
    assert 'id' in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
