#!/usr/bin/env python3
"""
Extract unique channel URLs from Apify YouTube scraper results
Creates a text file ready to paste into the email extractor
"""

import pandas as pd
import sys

if len(sys.argv) != 2:
    print("Usage: python3 extract_channel_urls.py <videos.csv>")
    print("\nExample:")
    print("  python3 extract_channel_urls.py dataset_youtube_scraper.csv")
    sys.exit(1)

input_file = sys.argv[1]

print(f"\nLoading: {input_file}")
df = pd.read_csv(input_file)

# Find channel URL column
if 'channelUrl' in df.columns:
    channel_col = 'channelUrl'
elif 'channel_url' in df.columns:
    channel_col = 'channel_url'
else:
    print(f"\n❌ ERROR: Cannot find channel URL column")
    print(f"Available columns: {list(df.columns)}")
    sys.exit(1)

# Get unique channel URLs
channels = df[channel_col].dropna().unique()

print(f"✓ Found {len(channels)} unique channels")

# Save to file
output_file = 'channel_urls.txt'
with open(output_file, 'w') as f:
    for channel in channels:
        f.write(f"{channel}\n")

print(f"✓ Saved to {output_file}")
print(f"\nNext steps:")
print(f"1. Go to: https://console.apify.com/actors/dataovercoffee~youtube-channel-business-email-scraper")
print(f"2. Copy and paste the contents of {output_file} into the input")
print(f"3. Run the scraper")
print(f"4. Download the results when complete")
print(f"\nTo view the URLs:")
print(f"  cat {output_file}\n")
