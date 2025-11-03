#!/usr/bin/env python3
"""
Email Delivery Module - Mailgun/SendGrid Integration
Handles email delivery with S3 pre-signed URLs and compliance validation.
"""

import os
import re
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from dataclasses import dataclass

try:
    import boto3
    from botocore.exceptions import ClientError
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False
    ClientError = Exception  # Fallback for type hints

import requests

from src.models.types import (
    EmailMessage,
    EmailDeliveryResult,
    EmailDeliveryStatus,
    EmailAttachment
)


logger = logging.getLogger(__name__)


class EmailDeliveryError(Exception):
    """Custom exception for email delivery failures"""
    pass


class EmailComplianceError(Exception):
    """Custom exception for compliance validation failures"""
    pass


class EmailDelivery:
    """Handle email delivery via Mailgun or SendGrid with compliance."""

    def __init__(
        self,
        api_key: str,
        from_email: str,
        from_name: str = "Brent",
        s3_bucket: Optional[str] = None,
        aws_region: str = "us-east-1",
        service: Optional[str] = None
    ):
        """
        Initialize email delivery service.

        Args:
            api_key: Mailgun or SendGrid API key
            from_email: Sender email address
            from_name: Sender display name
            s3_bucket: S3 bucket name for PDF storage
            aws_region: AWS region for S3
            service: Force specific service ('mailgun' or 'sendgrid')
        """
        self.api_key = api_key
        self.from_email = from_email
        self.from_name = from_name
        self.s3_bucket = s3_bucket
        self.aws_region = aws_region

        # Auto-detect service from API key if not specified
        if service:
            self.service = service.lower()
        else:
            self.service = self._detect_service(api_key)

        # Initialize S3 client if bucket provided
        self.s3_client = None
        if s3_bucket:
            if not BOTO3_AVAILABLE:
                logger.warning("boto3 not available - S3 features disabled")
            else:
                try:
                    self.s3_client = boto3.client('s3', region_name=aws_region)
                except Exception as e:
                    logger.warning(f"Failed to initialize S3 client: {e}")

        logger.info(f"Initialized {self.service} email delivery service")

    @staticmethod
    def _detect_service(api_key: str) -> str:
        """
        Auto-detect email service from API key format.

        Args:
            api_key: API key to analyze

        Returns:
            Service name ('mailgun' or 'sendgrid')
        """
        # Mailgun keys typically start with "key-" or are longer alphanumeric
        # SendGrid keys typically start with "SG."
        if api_key.startswith("SG."):
            return "sendgrid"
        else:
            return "mailgun"

    def generate_presigned_url(
        self,
        s3_path: str,
        expires_in: int = 604800  # 7 days in seconds
    ) -> str:
        """
        Generate S3 pre-signed URL for PDF download.

        Args:
            s3_path: S3 object key (path within bucket)
            expires_in: URL expiration time in seconds (default: 7 days)

        Returns:
            Pre-signed URL

        Raises:
            EmailDeliveryError: If S3 client not initialized or URL generation fails
        """
        if not self.s3_client:
            raise EmailDeliveryError("S3 client not initialized")

        if not self.s3_bucket:
            raise EmailDeliveryError("S3 bucket not configured")

        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.s3_bucket,
                    'Key': s3_path
                },
                ExpiresIn=expires_in
            )
            logger.debug(f"Generated pre-signed URL for {s3_path} (expires in {expires_in}s)")
            return url
        except ClientError as e:
            logger.error(f"Failed to generate pre-signed URL for {s3_path}: {e}")
            raise EmailDeliveryError(f"S3 URL generation failed: {str(e)}")

    def build_email_template(
        self,
        recipient: str,
        title: str,
        ebook_url: str,
        insights_url: str,
        uid: str
    ) -> dict:
        """
        Build email template with exact wording from spec.

        Args:
            recipient: Recipient name
            title: Webinar title
            ebook_url: URL to ebook PDF
            insights_url: URL to insights PDF
            uid: Unique identifier for tracking

        Returns:
            Email template dict with 'to', 'subject', 'html', 'text' keys
        """
        subject = "Outstanding webinar! Free ebook + lead magnet inside"

        # Extract first name from email or use full recipient
        recipient_name = recipient.split('@')[0].split('.')[0].capitalize()

        html_content = f"""<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <p>Hi {recipient_name},</p>

    <p>Your webinar "<strong>{title}</strong>" was outstanding! I thought you would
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
    {self.from_name}</p>

    <p style="font-size: 0.9em; color: #666;">
    P.S. The guide can be used as an effective lead magnet for your next webinar to
    capture more leads.
    </p>

    <hr style="border: none; border-top: 1px solid #ccc; margin: 30px 0;">

    <p style="font-size: 0.8em; color: #999;">
    <a href="{{{{unsubscribe_url}}}}">Unsubscribe</a> |
    123 Business St, Suite 100, City, ST 12345
    </p>
</body>
</html>"""

        text_content = f"""Hi {recipient_name},

Your webinar "{title}" was outstanding! I thought you would appreciate this ebook and guide.

Download your materials:
- Ebook: {ebook_url}
- Insights: {insights_url}

Service pricing:
- $1,000 per webinar
- $4,500/month unlimited

Contact me if interested!

Best regards,
{self.from_name}

Unsubscribe: {{{{unsubscribe_url}}}}"""

        return {
            'to': recipient,
            'subject': subject,
            'html': html_content,
            'text': text_content
        }

    def validate_email_compliance(self, email: dict) -> list:
        """
        Validate email meets compliance requirements (CAN-SPAM).

        Args:
            email: Email dict with 'subject', 'html', 'to' keys

        Returns:
            List of validation issues (empty list if compliant)
        """
        issues = []

        # Check for unsubscribe link (must be an actual link, not just the word)
        html_lower = email.get('html', '').lower()
        has_unsubscribe_link = (
            '<a' in html_lower and
            'unsubscribe' in html_lower and
            ('href' in html_lower or 'unsubscribe_url' in html_lower)
        )
        if not has_unsubscribe_link:
            issues.append("Missing unsubscribe link")

        # Check for physical address (at least one number)
        if not any(char.isdigit() for char in email.get('html', '')):
            issues.append("Missing physical address")

        # Check subject line length
        subject = email.get('subject', '')
        if len(subject) < 10:
            issues.append("Subject line too short (minimum 10 characters)")

        # Check recipient email format
        recipient = email.get('to', '')
        if recipient and not self._is_valid_email(recipient):
            issues.append("Invalid recipient email address")

        if issues:
            logger.warning(f"Email compliance issues: {issues}")
        else:
            logger.debug("Email passed compliance validation")

        return issues

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Validate email address format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    def send_email(self, email_message: EmailMessage) -> EmailDeliveryResult:
        """
        Send email via Mailgun or SendGrid.

        Args:
            email_message: EmailMessage dataclass instance

        Returns:
            EmailDeliveryResult with delivery status

        Raises:
            EmailDeliveryError: If sending fails after retries
        """
        # Build email data
        email_data = {
            'to': email_message.to_email,
            'subject': email_message.subject,
            'html': email_message.html_content,
            'from': email_message.from_email
        }

        # Validate compliance
        compliance_issues = self.validate_email_compliance(email_data)
        if compliance_issues:
            error_msg = "; ".join(compliance_issues)
            logger.error(f"Compliance validation failed: {error_msg}")
            return EmailDeliveryResult(
                delivery_id=self._generate_delivery_id(),
                job_id=email_message.video_id,
                video_id=email_message.video_id,
                recipient_email=email_message.to_email,
                subject=email_message.subject,
                sent_at=datetime.now(),
                status=EmailDeliveryStatus.FAILED,
                error_message=f"Compliance validation failed: {error_msg}"
            )

        # Send via appropriate service
        try:
            if self.service == "sendgrid":
                result = self._send_via_sendgrid(email_message)
            else:
                result = self._send_via_mailgun(email_message)

            logger.info(f"Email sent successfully to {email_message.to_email}")
            return result

        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return EmailDeliveryResult(
                delivery_id=self._generate_delivery_id(),
                job_id=email_message.video_id,
                video_id=email_message.video_id,
                recipient_email=email_message.to_email,
                subject=email_message.subject,
                sent_at=datetime.now(),
                status=EmailDeliveryStatus.FAILED,
                error_message=str(e)
            )

    def _send_via_mailgun(self, email_message: EmailMessage) -> EmailDeliveryResult:
        """Send email via Mailgun API."""
        # Mailgun requires domain in API URL
        # Extract domain from from_email
        domain = email_message.from_email.split('@')[1]

        url = f"https://api.mailgun.net/v3/{domain}/messages"

        data = {
            "from": f"{email_message.from_name or self.from_name} <{email_message.from_email}>",
            "to": email_message.to_email,
            "subject": email_message.subject,
            "html": email_message.html_content,
        }

        # Add reply-to if specified
        if email_message.reply_to:
            data["h:Reply-To"] = email_message.reply_to

        # Add attachments if any
        files = []
        if email_message.attachments:
            # Note: For production, decode base64 and send as files
            # This is simplified for now
            logger.warning("Mailgun attachments not fully implemented")

        try:
            response = requests.post(
                url,
                auth=("api", self.api_key),
                data=data,
                timeout=30
            )
            response.raise_for_status()

            response_data = response.json()
            message_id = response_data.get('id', '')

            return EmailDeliveryResult(
                delivery_id=self._generate_delivery_id(),
                job_id=email_message.video_id,
                video_id=email_message.video_id,
                recipient_email=email_message.to_email,
                subject=email_message.subject,
                sent_at=datetime.now(),
                sendgrid_message_id=message_id,
                status=EmailDeliveryStatus.SENT,
                attachment_count=len(email_message.attachments)
            )

        except requests.exceptions.RequestException as e:
            logger.error(f"Mailgun API error: {e}")
            raise EmailDeliveryError(f"Mailgun delivery failed: {str(e)}")

    def _send_via_sendgrid(self, email_message: EmailMessage) -> EmailDeliveryResult:
        """Send email via SendGrid API."""
        url = "https://api.sendgrid.com/v3/mail/send"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # Build SendGrid payload
        payload = {
            "personalizations": [
                {
                    "to": [{"email": email_message.to_email}],
                    "subject": email_message.subject
                }
            ],
            "from": {
                "email": email_message.from_email,
                "name": email_message.from_name or self.from_name
            },
            "content": [
                {
                    "type": "text/html",
                    "value": email_message.html_content
                }
            ]
        }

        # Add reply-to if specified
        if email_message.reply_to:
            payload["reply_to"] = {"email": email_message.reply_to}

        # Add attachments if any
        if email_message.attachments:
            payload["attachments"] = []
            for attachment in email_message.attachments:
                payload["attachments"].append({
                    "content": attachment.content_base64,
                    "type": attachment.content_type,
                    "filename": attachment.filename,
                    "disposition": attachment.disposition
                })

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()

            # SendGrid returns message ID in X-Message-Id header
            message_id = response.headers.get('X-Message-Id', '')

            return EmailDeliveryResult(
                delivery_id=self._generate_delivery_id(),
                job_id=email_message.video_id,
                video_id=email_message.video_id,
                recipient_email=email_message.to_email,
                subject=email_message.subject,
                sent_at=datetime.now(),
                sendgrid_message_id=message_id,
                status=EmailDeliveryStatus.SENT,
                attachment_count=len(email_message.attachments)
            )

        except requests.exceptions.RequestException as e:
            logger.error(f"SendGrid API error: {e}")
            raise EmailDeliveryError(f"SendGrid delivery failed: {str(e)}")

    def track_delivery_status(self, delivery_id: str) -> EmailDeliveryStatus:
        """
        Track delivery status for a sent email.

        Args:
            delivery_id: Delivery ID from EmailDeliveryResult

        Returns:
            Current EmailDeliveryStatus

        Note:
            This requires webhook setup with Mailgun/SendGrid for real-time tracking.
            For production, implement webhook handlers and database tracking.
        """
        # This is a placeholder - real implementation would:
        # 1. Query webhook event database
        # 2. Check SendGrid Activity Feed API
        # 3. Query Mailgun Events API

        logger.warning("Delivery status tracking not fully implemented")
        return EmailDeliveryStatus.SENT

    @staticmethod
    def _generate_delivery_id() -> str:
        """Generate unique delivery ID."""
        import uuid
        return str(uuid.uuid4())


# Convenience functions for common operations

def send_webinar_ebook_email(
    recipient_email: str,
    recipient_name: str,
    webinar_title: str,
    ebook_s3_path: str,
    insights_s3_path: str,
    video_id: str,
    api_key: str,
    from_email: str,
    s3_bucket: str,
    from_name: str = "Brent",
    service: Optional[str] = None
) -> EmailDeliveryResult:
    """
    Send webinar ebook email with all materials.

    This is a convenience function that handles the complete flow:
    1. Initialize email delivery service
    2. Generate pre-signed S3 URLs
    3. Build email template
    4. Send email with compliance validation

    Args:
        recipient_email: Email address to send to
        recipient_name: Recipient display name
        webinar_title: Title of the webinar
        ebook_s3_path: S3 path to ebook PDF
        insights_s3_path: S3 path to insights PDF
        video_id: Video ID for tracking
        api_key: Mailgun or SendGrid API key
        from_email: Sender email address
        s3_bucket: S3 bucket name
        from_name: Sender display name
        service: Force specific service ('mailgun' or 'sendgrid')

    Returns:
        EmailDeliveryResult with delivery status
    """
    # Initialize email delivery
    delivery = EmailDelivery(
        api_key=api_key,
        from_email=from_email,
        from_name=from_name,
        s3_bucket=s3_bucket,
        service=service
    )

    # Generate pre-signed URLs (7 days expiry)
    ebook_url = delivery.generate_presigned_url(ebook_s3_path, expires_in=604800)
    insights_url = delivery.generate_presigned_url(insights_s3_path, expires_in=604800)

    # Build email template
    email_template = delivery.build_email_template(
        recipient=recipient_email,
        title=webinar_title,
        ebook_url=ebook_url,
        insights_url=insights_url,
        uid=video_id
    )

    # Create email message
    email_message = EmailMessage(
        to_email=recipient_email,
        subject=email_template['subject'],
        html_content=email_template['html'],
        attachments=[],  # PDFs sent as links, not attachments
        from_email=from_email,
        video_id=video_id,
        video_title=webinar_title,
        from_name=from_name
    )

    # Send email
    return delivery.send_email(email_message)


if __name__ == "__main__":
    # Example usage
    import sys

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Example: Send test email
    if len(sys.argv) > 1:
        test_recipient = sys.argv[1]

        # Mock data for testing
        result = send_webinar_ebook_email(
            recipient_email=test_recipient,
            recipient_name="Test User",
            webinar_title="Example Webinar 2025",
            ebook_s3_path="pdfs/00001/ebook.pdf",
            insights_s3_path="pdfs/00001/insights.pdf",
            video_id="00001",
            api_key=os.getenv("MAILGUN_API_KEY", ""),
            from_email=os.getenv("FROM_EMAIL", "test@example.com"),
            s3_bucket=os.getenv("S3_BUCKET", "webinar-pdfs")
        )

        print(f"Email delivery result: {result.status}")
    else:
        print("Usage: python email_delivery.py <recipient_email>")
