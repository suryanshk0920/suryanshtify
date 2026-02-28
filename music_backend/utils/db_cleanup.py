"""
Database cleanup utility to remove duplicates and check data integrity
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.supabase_service import SupabaseService
import requests

def check_songs():
    """Check all songs in database"""
    supabase = SupabaseService()
    
    print("Fetching all songs...")
    result = supabase.get_songs(page=1, page_size=100)
    songs = result["songs"]
    
    print(f"\nTotal songs: {len(songs)}")
    print("\n" + "="*80)
    
    for i, song in enumerate(songs, 1):
        print(f"\n{i}. {song['title']}")
        print(f"   Artist: {song['artist']}")
        print(f"   Album: {song['album']}")
        print(f"   ID: {song['id']}")
        print(f"   Hash: {song['file_hash']}")
        print(f"   URL: {song['file_url']}")
    
    return songs

def find_duplicates(songs):
    """Find duplicate songs by hash"""
    hash_map = {}
    duplicates = []
    
    for song in songs:
        file_hash = song['file_hash']
        if file_hash in hash_map:
            duplicates.append({
                'original': hash_map[file_hash],
                'duplicate': song
            })
        else:
            hash_map[file_hash] = song
    
    return duplicates

def delete_song(song_id):
    """Delete a song from database"""
    supabase = SupabaseService()
    
    try:
        url = f"{supabase.base_url}/rest/v1/songs"
        params = {"id": f"eq.{song_id}"}
        
        response = requests.delete(url, headers=supabase.headers, params=params)
        response.raise_for_status()
        
        print(f"✓ Deleted song: {song_id}")
        return True
    except Exception as e:
        print(f"✗ Error deleting song {song_id}: {e}")
        return False

def test_streaming_url(song):
    """Test if streaming URL works"""
    try:
        supabase = SupabaseService()
        
        # Get file path
        file_url = song["file_url"]
        if "/object/public/" in file_url:
            file_path = file_url.split(f"/object/public/{supabase.bucket_name}/")[1]
        else:
            file_path = f"songs/{song['file_hash']}.m4a"
        
        # Generate URL
        streaming_url = supabase.generate_signed_url(file_path)
        
        # Test URL
        response = requests.head(streaming_url, timeout=5)
        
        if response.status_code in [200, 206]:
            print(f"✓ Streaming URL works: {song['title']}")
            return True
        else:
            print(f"✗ Streaming URL failed ({response.status_code}): {song['title']}")
            return False
    
    except Exception as e:
        print(f"✗ Error testing URL for {song['title']}: {e}")
        return False

if __name__ == "__main__":
    print("="*80)
    print("DATABASE CLEANUP UTILITY")
    print("="*80)
    
    # Check all songs
    songs = check_songs()
    
    # Find duplicates
    print("\n" + "="*80)
    print("CHECKING FOR DUPLICATES")
    print("="*80)
    
    duplicates = find_duplicates(songs)
    
    if duplicates:
        print(f"\nFound {len(duplicates)} duplicate(s):")
        for dup in duplicates:
            print(f"\nOriginal: {dup['original']['title']} (ID: {dup['original']['id']})")
            print(f"Duplicate: {dup['duplicate']['title']} (ID: {dup['duplicate']['id']})")
        
        # Ask to delete duplicates
        response = input("\nDelete duplicates? (yes/no): ")
        if response.lower() == 'yes':
            for dup in duplicates:
                delete_song(dup['duplicate']['id'])
            print("\n✓ Duplicates removed!")
    else:
        print("\n✓ No duplicates found!")
    
    # Test streaming URLs
    print("\n" + "="*80)
    print("TESTING STREAMING URLS")
    print("="*80)
    
    for song in songs:
        test_streaming_url(song)
    
    print("\n" + "="*80)
    print("CLEANUP COMPLETE")
    print("="*80)
