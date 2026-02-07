import os
import pandas as pd
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from dotenv import load_dotenv  # Import this

# Load environment variables from the .env file
load_dotenv()

# Get the key securely
API_KEY = os.getenv('YOUTUBE_API_KEY') 

if not API_KEY:
    raise ValueError("No API Key found. Please check your .env file.")

# ================= CONFIGURATION =================
CHANNEL_HANDLES = [
    '@MagnatesMedia',
    '@johnnyharris',
    '@LEMMiNO',
    '@fern-tv',
    '@SunnyV2',
    '@Vox',
    '@The_SaqlainKhan',
    '@dhruvrathee',
    '@LivyArchive'
    # Add as many channels as you want here
]
# =================================================

def get_channel_id(youtube, handle):
    """Converts a handle (e.g., @MrBeast) to a Channel ID."""
    try:
        request = youtube.channels().list(
            part='id',
            forHandle=handle
        )
        response = request.execute()
        if 'items' in response and len(response['items']) > 0:
            return response['items'][0]['id']
        else:
            print(f"Error: Could not find channel for handle {handle}")
            return None
    except HttpError as e:
        print(f"API Error looking up {handle}: {e}")
        return None

def get_top_videos(youtube, channel_id, limit=5):
    """Fetches top N videos by view count for a specific channel ID."""
    video_data = []
    
    # Step 1: Search for top videos (returns IDs only to save quota)
    try:
        search_response = youtube.search().list(
            part='id',
            channelId=channel_id,
            order='viewCount',  # The magic filter
            maxResults=limit,
            type='video'
        ).execute()
        
        video_ids = [item['id']['videoId'] for item in search_response.get('items', [])]
        
        if not video_ids:
            return []

        # Step 2: Get full details (Tags, Thumbnails, Exact Views)
        # Search API doesn't give tags, so we need this second call
        stats_response = youtube.videos().list(
            part='snippet,statistics',
            id=','.join(video_ids)
        ).execute()

        for item in stats_response.get('items', []):
            snippet = item['snippet']
            stats = item['statistics']
            
            # Get best available thumbnail
            thumb = snippet['thumbnails'].get('maxres', snippet['thumbnails'].get('high'))
            
            video_data.append({
                'Channel': snippet['channelTitle'],
                'Title': snippet['title'],
                'Views': int(stats.get('viewCount', 0)),
                'Publish Date': snippet['publishedAt'][:10],
                'Keywords': ", ".join(snippet.get('tags', [])), # Join list into string
                'Thumbnail URL': thumb['url'] if thumb else 'N/A',
                'Video URL': f"https://www.youtube.com/watch?v={item['id']}"
            })
            
    except HttpError as e:
        print(f"An error occurred: {e}")

    return video_data

def main():
    youtube = build('youtube', 'v3', developerKey=API_KEY)
    all_data = []

    print(f"Processing {len(CHANNEL_HANDLES)} channels...")

    for handle in CHANNEL_HANDLES:
        print(f"Fetching data for: {handle}")
        channel_id = get_channel_id(youtube, handle)
        
        if channel_id:
            top_vids = get_top_videos(youtube, channel_id)
            all_data.extend(top_vids)
    
    # Export to CSV
    if all_data:
        df = pd.DataFrame(all_data)
        filename = 'top_videos_data.csv'
        df.to_csv(filename, index=False, encoding='utf-8-sig') # utf-8-sig handles emojis
        print(f"\nSUCCESS! Saved {len(df)} videos to '{filename}'")
        print(df[['Channel', 'Title', 'Views']].head()) # Preview
    else:
        print("No data found.")

if __name__ == '__main__':
    main()