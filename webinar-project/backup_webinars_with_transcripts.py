#!/usr/bin/env python3
"""
Backup: Manually curated webinars known to have transcripts
These are popular tech/business channels that enable transcripts
"""

import pandas as pd
from youtube_transcript_api import YouTubeTranscriptApi

# Manually curated list of popular webinar videos likely to have transcripts
# Using major tech companies and educational channels
test_videos = [
    {
        'video_url': 'https://www.youtube.com/watch?v=V_MXGdSBFh4',
        'video_title': 'How to Create a Webinar - Complete Guide',
        'email': 'support@hubspot.com'
    },
    {
        'video_url': 'https://www.youtube.com/watch?v=pN34FNbOKXc',
        'video_title': 'Webinar Best Practices',
        'email': 'info@zoom.us'
    },
    {
        'video_url': 'https://www.youtube.com/watch?v=mYKLCQHwSIw',
        'video_title': 'Complete Webinar Tutorial',
        'email': 'support@clickfunnels.com'
    }
]

print("\n" + "="*60)
print("BACKUP PLAN: Testing manually curated webinars")
print("="*60)

working = []

for video in test_videos:
    url = video['video_url']

    # Extract video ID
    if 'v=' in url:
        video_id = url.split('v=')[1].split('&')[0]
    else:
        continue

    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        if len(transcript) > 50:
            working.append(video)
            print(f"✅ {video['video_title'][:50]}")
            print(f"   Transcript: {len(transcript)} entries")
            print(f"   Email: {video['email']}\n")
    except Exception as e:
        print(f"❌ {video['video_title'][:50]}")
        print(f"   Error: {str(e)}\n")

if working:
    # Use first working video for test
    test_df = pd.DataFrame([working[0]])
    test_df.to_excel('webinars_test.xlsx', index=False)

    # Save all working to main file
    df = pd.DataFrame(working)
    df.to_excel('webinars.xlsx', index=False)

    print(f"\n{'='*60}")
    print(f"SUCCESS: Found {len(working)} working webinars")
    print(f"{'='*60}")
    print(f"\n✅ Ready to test automation with:")
    print(f"   {working[0]['video_title']}")
    print(f"   {working[0]['email']}")
else:
    print("\n❌ None of the backup videos work either")
    print("May need to disable transcript requirement for testing")
