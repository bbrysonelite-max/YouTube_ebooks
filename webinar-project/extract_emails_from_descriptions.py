#!/usr/bin/env python3
"""
Extract emails from video descriptions
Uses the data we already have from apify_webinars_fresh.csv
"""

import pandas as pd
import re

print("\n" + "="*60)
print("EXTRACTING EMAILS FROM VIDEO DESCRIPTIONS")
print("="*60)

# Load the fresh webinar data
df = pd.read_csv('apify_webinars_fresh.csv')
print(f"\nLoaded {len(df)} webinars")

# Email regex pattern
email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

# Extract emails from text field
emails_extracted = []

for idx, row in df.iterrows():
    video_url = row.get('url')
    video_title = row.get('title')
    text = str(row.get('text', ''))

    # Find emails in description
    emails = re.findall(email_pattern, text)

    if emails:
        # Take the first email found
        email = emails[0]
        # Filter out common spam/no-reply emails
        if not any(x in email.lower() for x in ['noreply', 'no-reply', 'donotreply']):
            emails_extracted.append({
                'video_url': video_url,
                'video_title': video_title,
                'email': email
            })

print(f"✅ Found {len(emails_extracted)} webinars with emails")

if len(emails_extracted) > 0:
    # Create DataFrame
    df_ready = pd.DataFrame(emails_extracted)

    # Save to Excel
    df_ready.to_excel('webinars.xlsx', index=False)
    print(f"📄 Saved to webinars.xlsx")

    print(f"\nFirst 10 webinars with emails:")
    for i in range(min(10, len(df_ready))):
        print(f"  {i+1}. {df_ready['video_title'].iloc[i]}")
        print(f"     Email: {df_ready['email'].iloc[i]}")

    print(f"\n✅ READY TO TEST: python3 webinar_automation_sendgrid.py")
    print(f"   (Will process {len(df_ready)} webinars)")
else:
    print(f"\n❌ No emails found in descriptions")
    print(f"   Need to manually add emails or use paid email extractor")
