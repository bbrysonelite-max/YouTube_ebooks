#!/usr/bin/env python3
"""
Email Hunter Integration - Find Professional Emails

Uses Hunter.io API to find verified emails for YouTube channels.
Alternative to regex parsing when emails aren't in descriptions.

Hunter.io Plans:
- Free: 25 searches/month
- Starter: $49/mo - 500 searches
- Growth: $99/mo - 2,500 searches
- Business: $199/mo - 10,000 searches
"""

import os
import requests
from typing import Optional, List, Dict
from urllib.parse import urlparse


class EmailHunter:
    """
    Find professional emails using Hunter.io API.
    Extracts domain from channel URL and finds verified emails.
    """

    def __init__(self, api_key: Optional[str] = None):
        """Initialize with Hunter.io API key."""
        self.api_key = api_key or os.getenv('HUNTER_API_KEY')
        if not self.api_key:
            raise ValueError("Hunter.io API key required. Set HUNTER_API_KEY env var.")

        self.base_url = "https://api.hunter.io/v2"

    def domain_search(self, domain: str, limit: int = 10) -> List[Dict]:
        """
        Find all emails for a domain.

        Args:
            domain: Domain to search (e.g., 'example.com')
            limit: Max number of emails to return

        Returns:
            List of email dicts with verification status
        """
        endpoint = f"{self.base_url}/domain-search"

        params = {
            'domain': domain,
            'api_key': self.api_key,
            'limit': limit
        }

        print(f"Searching Hunter.io for: {domain}")

        response = requests.get(endpoint, params=params)
        response.raise_for_status()

        data = response.json()

        if 'data' not in data or 'emails' not in data['data']:
            return []

        emails = data['data']['emails']

        print(f"✓ Found {len(emails)} emails for {domain}")

        return emails

    def email_verifier(self, email: str) -> Dict:
        """
        Verify if an email address is valid and deliverable.

        Args:
            email: Email address to verify

        Returns:
            Dict with verification details and score
        """
        endpoint = f"{self.base_url}/email-verifier"

        params = {
            'email': email,
            'api_key': self.api_key
        }

        response = requests.get(endpoint, params=params)
        response.raise_for_status()

        data = response.json()

        if 'data' not in data:
            return {}

        return data['data']

    def email_finder(self, domain: str, first_name: str, last_name: str) -> Optional[Dict]:
        """
        Find specific person's email at domain.

        Args:
            domain: Company domain
            first_name: Person's first name
            last_name: Person's last name

        Returns:
            Dict with email and confidence score
        """
        endpoint = f"{self.base_url}/email-finder"

        params = {
            'domain': domain,
            'first_name': first_name,
            'last_name': last_name,
            'api_key': self.api_key
        }

        response = requests.get(endpoint, params=params)
        response.raise_for_status()

        data = response.json()

        if 'data' not in data:
            return None

        return data['data']

    def extract_domain_from_url(self, url: str) -> Optional[str]:
        """Extract domain from URL."""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc or parsed.path
            # Remove www.
            domain = domain.replace('www.', '')
            return domain if domain else None
        except:
            return None

    def find_channel_email(self, channel_url: str, channel_description: str = "") -> Optional[Dict]:
        """
        Find email for YouTube channel.

        Strategy:
        1. Look for website link in channel description
        2. Extract domain from website
        3. Search Hunter.io for domain emails
        4. Return best match (CEO, contact, info, etc.)

        Args:
            channel_url: YouTube channel URL
            channel_description: Channel about/description text

        Returns:
            Dict with email and confidence score
        """
        print(f"\n{'='*70}")
        print("EMAIL HUNTER - Finding Channel Email")
        print(f"{'='*70}")
        print(f"\nChannel: {channel_url}")

        # Step 1: Extract website from description
        import re
        url_pattern = r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b[-a-zA-Z0-9()@:%_\+.~#?&//=]*'
        urls = re.findall(url_pattern, channel_description)

        # Filter out YouTube/social media URLs
        blocklist = ['youtube.com', 'youtu.be', 'facebook.com', 'twitter.com',
                      'instagram.com', 'linkedin.com', 'tiktok.com']

        website_urls = [
            url for url in urls
            if not any(blocked in url.lower() for blocked in blocklist)
        ]

        if not website_urls:
            print("✗ No website found in channel description")
            return None

        print(f"\n✓ Found website: {website_urls[0]}")

        # Step 2: Extract domain
        domain = self.extract_domain_from_url(website_urls[0])
        if not domain:
            print("✗ Could not extract domain")
            return None

        print(f"✓ Domain: {domain}")

        # Step 3: Search Hunter.io
        try:
            emails = self.domain_search(domain, limit=20)

            if not emails:
                print("✗ No emails found for domain")
                return None

            # Step 4: Rank emails by usefulness
            ranked = self._rank_emails(emails)

            if ranked:
                best = ranked[0]
                print(f"\n✓ Best email found:")
                print(f"  Email: {best['value']}")
                print(f"  Type: {best.get('type', 'unknown')}")
                print(f"  Confidence: {best.get('confidence', 0)}")
                print(f"  Status: {best.get('verification', {}).get('status', 'unknown')}")

                return {
                    'email': best['value'],
                    'type': best.get('type', 'unknown'),
                    'confidence': best.get('confidence', 0),
                    'verification_status': best.get('verification', {}).get('status', 'unknown'),
                    'domain': domain,
                    'source': 'hunter.io'
                }

            return None

        except requests.exceptions.HTTPError as e:
            print(f"✗ Hunter.io API error: {e}")
            if e.response.status_code == 401:
                print("  Check your HUNTER_API_KEY")
            elif e.response.status_code == 429:
                print("  Rate limit exceeded - upgrade plan")
            return None

    def _rank_emails(self, emails: List[Dict]) -> List[Dict]:
        """
        Rank emails by usefulness for outreach.

        Priority:
        1. CEO/Founder/Owner (highest authority)
        2. Marketing/Business Development
        3. General contact/info
        4. Other

        Also considers verification status.
        """
        def score_email(email):
            score = 0

            # Position/type scoring
            email_type = email.get('type', '').lower()
            position = email.get('position', '').lower()

            if any(word in position for word in ['ceo', 'founder', 'owner', 'president']):
                score += 100
            elif any(word in position for word in ['marketing', 'business', 'development', 'growth']):
                score += 80
            elif email_type in ['generic']:
                score += 60
            else:
                score += 40

            # Verification status
            verification = email.get('verification', {})
            status = verification.get('status', '').lower()

            if status == 'valid':
                score += 50
            elif status == 'accept_all':
                score += 30
            elif status == 'webmail':
                score += 20

            # Confidence score
            confidence = email.get('confidence', 0)
            score += confidence

            return score

        ranked = sorted(emails, key=score_email, reverse=True)
        return ranked


# Example usage
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python email_hunter.py <channel_url> [description]")
        print("\nExample:")
        print('  python email_hunter.py "https://youtube.com/@channel" "Visit us at https://example.com"')
        sys.exit(1)

    channel_url = sys.argv[1]
    description = sys.argv[2] if len(sys.argv) > 2 else ""

    # Initialize hunter
    hunter = EmailHunter()

    # Find email
    result = hunter.find_channel_email(channel_url, description)

    if result:
        print(f"\n{'='*70}")
        print("SUCCESS - Email Found")
        print(f"{'='*70}")
        print(f"\nEmail: {result['email']}")
        print(f"Type: {result['type']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Domain: {result['domain']}")
    else:
        print("\n✗ No email found")
