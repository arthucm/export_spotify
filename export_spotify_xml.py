import spotipy
from spotipy.oauth2 import SpotifyOAuth
import xml.etree.ElementTree as ET
from dotenv import load_dotenv
from datetime import datetime
import os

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
    limit = 50
    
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
    limit = 100
    
    while True:
        response = sp.playlist_tracks(playlist_id, limit=limit, offset=offset)
        tracks.extend(response['items'])
        
        if len(response['items']) < limit:
            break
        offset += limit
    
    return tracks

def export_playlist_to_xml(sp, playlist, output_folder='xml_exports'):
    """Export a single playlist to XML"""
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Create XML structure
    root = ET.Element('playlist')
    ET.SubElement(root, 'name').text = playlist['name']
    ET.SubElement(root, 'description').text = playlist.get('description', '')
    ET.SubElement(root, 'owner').text = playlist['owner']['display_name']
    ET.SubElement(root, 'spotify_url').text = playlist['external_urls']['spotify']
    ET.SubElement(root, 'total_tracks').text = str(playlist['tracks']['total'])
    
    tracks_element = ET.SubElement(root, 'tracks')
    
    # Add all tracks
    tracks = get_all_playlist_tracks(sp, playlist['id'])
    for item in tracks:
        track = item['track']
        if track:  # Skip unavailable tracks
            track_element = ET.SubElement(tracks_element, 'track')
            
            # Basic track info
            ET.SubElement(track_element, 'name').text = track['name']
            ET.SubElement(track_element, 'duration_ms').text = str(track['duration_ms'])
            ET.SubElement(track_element, 'spotify_uri').text = track['uri']
            ET.SubElement(track_element, 'added_at').text = item.get('added_at', '')
            
            # Artists
            artists_element = ET.SubElement(track_element, 'artists')
            for artist in track['artists']:
                artist_element = ET.SubElement(artists_element, 'artist')
                ET.SubElement(artist_element, 'name').text = artist['name']
                ET.SubElement(artist_element, 'spotify_uri').text = artist['uri']
            
            # Album info
            album_element = ET.SubElement(track_element, 'album')
            ET.SubElement(album_element, 'name').text = track['album']['name']
            ET.SubElement(album_element, 'release_date').text = track['album']['release_date']
            ET.SubElement(album_element, 'spotify_uri').text = track['album']['uri']
    
    # Create XML tree
    tree = ET.ElementTree(root)
    ET.indent(tree, space="\t", level=0)
    
    # Create safe filename
    safe_name = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in playlist['name'])
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{output_folder}/{safe_name}_{timestamp}.xml"
    
    # Write to file
    tree.write(filename, encoding='utf-8', xml_declaration=True)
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
            export_playlist_to_xml(sp, playlist)
        
        print("\nAll playlists exported to XML successfully!")
    
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()