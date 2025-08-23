import spotipy
from spotipy.oauth2 import SpotifyOAuth
import csv
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv('info.env')
SPOTIPY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIPY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
SPOTIPY_REDIRECT_URI = os.getenv('SPOTIFY_REDIRECT_URI')
USERNAME = 'arthu'  # Your Spotify username (optional)

# Authentication scope
SCOPE = "playlist-read-private"

def authenticate_spotify():
    """Authenticate with Spotify API"""
    return spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=SPOTIPY_CLIENT_ID,
        client_secret=SPOTIPY_CLIENT_SECRET,
        redirect_uri=SPOTIPY_REDIRECT_URI,
        scope=SCOPE,
        username=USERNAME,
        cache_path=".cache"
    ))

def get_all_playlists(sp):
    """Get all playlists for the current user with pagination handling"""
    playlists = []
    offset = 0
    limit = 50  # Maximum allowed by API
    
    while True:
        response = sp.current_user_playlists(limit=limit, offset=offset)
        playlists.extend(response['items'])
        
        if len(response['items']) < limit:
            break
        offset += limit
    
    return playlists

def get_all_playlist_tracks(sp, playlist_id):
    """Get all tracks from a playlist with pagination handling"""
    tracks = []
    offset = 0
    limit = 100  # Maximum allowed by API
    
    while True:
        response = sp.playlist_tracks(playlist_id, limit=limit, offset=offset)
        tracks.extend(response['items'])
        
        if len(response['items']) < limit:
            break
        offset += limit
    
    return tracks

def export_playlist_to_csv(sp, playlist, output_folder='exports'):
    """Export a single playlist to CSV"""
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Create a safe filename
    safe_name = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in playlist['name'])
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{output_folder}/{safe_name}_{timestamp}.csv"
    
    tracks = get_all_playlist_tracks(sp, playlist['id'])
    
    with open(filename, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['Artist', 'Track', 'Album', 'Track URI', 'Added At'])
        
        for item in tracks:
            track = item['track']
            if track:  # Sometimes tracks can be None if they're unavailable
                artists = ", ".join([artist['name'] for artist in track['artists']])
                writer.writerow([
                    artists,
                    track['name'],
                    track['album']['name'],
                    track['uri'],
                    item.get('added_at', '')
                ])
    
    print(f"Exported {len(tracks)} tracks to {filename}")
    return filename

def main():
    try:
        # Authenticate
        sp = authenticate_spotify()
        
        # Get all playlists
        print("Fetching your playlists...")
        playlists = get_all_playlists(sp)
        
        if not playlists:
            print("No playlists found.")
            return
        
        print(f"Found {len(playlists)} playlists")
        
        # Export each playlist
        for i, playlist in enumerate(playlists, 1):
            print(f"\n[{i}/{len(playlists)}] Exporting '{playlist['name']}'...")
            export_playlist_to_csv(sp, playlist)
        
        print("\nAll playlists exported successfully!")
    
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()