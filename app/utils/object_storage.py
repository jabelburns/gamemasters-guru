"""
Object Storage utility for persistent image storage across deployments.
Uses Replit Object Storage to store creature portraits, tokens, and PDFs.
"""
from pathlib import Path
import os
from typing import Optional

# Optional import for environments where replit-object-storage isn't installed
try:
    from replit.object_storage import Client
    OBJECT_STORAGE_AVAILABLE = True
except ImportError:
    OBJECT_STORAGE_AVAILABLE = False
    print("[WARNING] replit-object-storage not installed - Object Storage features disabled")

class ObjectStorageService:
    """Service for uploading/downloading images to/from Replit Object Storage"""
    
    def __init__(self):
        """Initialize Object Storage client with BlindFaroffAmpersand bucket"""
        if not OBJECT_STORAGE_AVAILABLE:
            self.client = None
            self.bucket_name = None
            print("[WARNING] ObjectStorageService initialized without client - upload/download will fail")
            return
        
        # Use the correct BlindFaroffAmpersand bucket ID explicitly
        bucket_id = "replit-objstore-118410ad-c71b-4f57-b135-4a1bb3f35d3b"
        self.client = Client(bucket_id=bucket_id)
        self.bucket_name = "BlindFaroffAmpersand"
        print(f"[OBJECT_STORAGE] Connected to bucket: {self.bucket_name} (ID: {bucket_id})")
    
    def upload_image(self, local_file_path: str, storage_key: str) -> str:
        """
        Upload an image file to Object Storage
        
        Args:
            local_file_path: Path to the local file to upload
            storage_key: Key/path to store the file under (e.g., "portraits/creature_123.png")
        
        Returns:
            The storage key for accessing the file
        """
        if not OBJECT_STORAGE_AVAILABLE or self.client is None:
            raise RuntimeError("Object Storage not available - replit-object-storage package not installed")
        
        try:
            with open(local_file_path, 'rb') as f:
                file_bytes = f.read()
            
            # Upload to Object Storage
            self.client.upload_from_bytes(storage_key, file_bytes)
            
            print(f"[OBJECT_STORAGE] Uploaded {local_file_path} to {storage_key}")
            return storage_key
            
        except Exception as e:
            print(f"[OBJECT_STORAGE] Upload failed for {local_file_path}: {e}")
            raise
    
    def download_image(self, storage_key: str) -> bytes:
        """
        Download an image from Object Storage
        
        Args:
            storage_key: Key/path of the file in storage
        
        Returns:
            Image bytes
        """
        if not OBJECT_STORAGE_AVAILABLE or self.client is None:
            raise RuntimeError("Object Storage not available - replit-object-storage package not installed")
        
        try:
            image_bytes = self.client.download_as_bytes(storage_key)
            return image_bytes
        except Exception as e:
            print(f"[OBJECT_STORAGE] Download failed for {storage_key}: {e}")
            raise
    
    def exists(self, storage_key: str) -> bool:
        """Check if a file exists in Object Storage"""
        try:
            return self.client.exists(storage_key)
        except Exception as e:
            print(f"[OBJECT_STORAGE] Exists check failed for {storage_key}: {e}")
            return False
    
    def delete(self, storage_key: str) -> None:
        """Delete a file from Object Storage"""
        try:
            self.client.delete(storage_key)
            print(f"[OBJECT_STORAGE] Deleted {storage_key}")
        except Exception as e:
            print(f"[OBJECT_STORAGE] Delete failed for {storage_key}: {e}")
    
    def get_storage_key_from_path(self, file_path: str) -> str:
        """
        Convert a file path to an Object Storage key
        
        Args:
            file_path: Local file path (e.g., "static/exports/creature_portrait.png")
        
        Returns:
            Storage key (e.g., "exports/creature_portrait.png")
        """
        # Remove static/ prefix if present
        if file_path.startswith("static/"):
            file_path = file_path[7:]
        elif file_path.startswith("/static/"):
            file_path = file_path[8:]
        
        return file_path
    
    def get_url_path_from_storage_key(self, storage_key: str) -> str:
        """
        Convert an Object Storage key to a URL path for serving
        
        Args:
            storage_key: Object Storage key (e.g., "exports/creature_portrait.png")
        
        Returns:
            URL path (e.g., "/storage/exports/creature_portrait.png")
        """
        return f"/storage/{storage_key}"
