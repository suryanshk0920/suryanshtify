"""
List all files in Supabase Storage bucket
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.supabase_service import SupabaseService
import requests

def list_storage_files(prefix=""):
    """List all files in storage bucket"""
    supabase = SupabaseService()
    
    try:
        url = f"{supabase.base_url}/storage/v1/object/list/{supabase.bucket_name}"
        
        # List files
        response = requests.post(
            url,
            headers=supabase.headers,
            json={
                "prefix": prefix,
                "limit": 100,
                "offset": 0
            }
        )
        response.raise_for_status()
        
        files = response.json()
        
        print("="*80)
        print(f"FILES IN STORAGE BUCKET: {supabase.bucket_name}")
        if prefix:
            print(f"PREFIX: {prefix}")
        print("="*80)
        
        if files:
            print(f"\nFound {len(files)} file(s):\n")
            for file in files:
                print(f"Name: {file['name']}")
                print(f"Size: {file.get('metadata', {}).get('size', 'Unknown')} bytes")
                print(f"Created: {file.get('created_at', 'Unknown')}")
                
                # Build full path
                full_path = f"{prefix}{file['name']}" if prefix else file['name']
                print(f"Public URL: {supabase.base_url}/storage/v1/object/public/{supabase.bucket_name}/{full_path}")
                print("-" * 80)
        else:
            print(f"\n⚠️  No files found with prefix '{prefix}'")
        
        return files
    
    except Exception as e:
        print(f"Error listing storage files: {e}")
        return []

if __name__ == "__main__":
    print("\n### ROOT LEVEL ###")
    root_files = list_storage_files("")
    
    print("\n### SONGS FOLDER ###")
    songs_files = list_storage_files("songs/")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Root level: {len(root_files)} files")
    print(f"Songs folder: {len(songs_files)} files")
