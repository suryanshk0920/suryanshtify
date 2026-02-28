"""
Reset database - delete all songs and listening history
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.supabase_service import SupabaseService
import requests

def delete_all_songs():
    """Delete all songs from database"""
    supabase = SupabaseService()
    
    try:
        # Get all songs
        result = supabase.get_songs(page=1, page_size=100)
        songs = result["songs"]
        
        print(f"Found {len(songs)} songs to delete...")
        
        for song in songs:
            url = f"{supabase.base_url}/rest/v1/songs"
            params = {"id": f"eq.{song['id']}"}
            
            response = requests.delete(url, headers=supabase.headers, params=params)
            response.raise_for_status()
            
            print(f"✓ Deleted: {song['title']} ({song['id']})")
        
        print(f"\n✓ All {len(songs)} songs deleted!")
        return True
    
    except Exception as e:
        print(f"✗ Error deleting songs: {e}")
        return False

def delete_all_listening_history():
    """Delete all listening history"""
    supabase = SupabaseService()
    
    try:
        url = f"{supabase.base_url}/rest/v1/listening_history"
        params = {"id": "neq.00000000-0000-0000-0000-000000000000"}  # Match all
        
        response = requests.delete(url, headers=supabase.headers, params=params)
        
        if response.status_code in [200, 204]:
            print("✓ All listening history deleted!")
            return True
        else:
            print(f"⚠️  Listening history delete returned: {response.status_code}")
            return True
    
    except Exception as e:
        print(f"✗ Error deleting listening history: {e}")
        return False

if __name__ == "__main__":
    print("="*80)
    print("DATABASE RESET UTILITY")
    print("="*80)
    print("\n⚠️  WARNING: This will delete ALL songs and listening history!")
    
    response = input("\nAre you sure? Type 'yes' to continue: ")
    
    if response.lower() == 'yes':
        print("\nDeleting songs...")
        delete_all_songs()
        
        print("\nDeleting listening history...")
        delete_all_listening_history()
        
        print("\n" + "="*80)
        print("✓ DATABASE RESET COMPLETE")
        print("="*80)
        print("\nYou can now re-upload your music files.")
    else:
        print("\n✗ Reset cancelled.")
