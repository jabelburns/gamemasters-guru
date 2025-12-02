from pathlib import Path
from app.config import settings
from PIL import Image, ImageOps
import io

# Register HEIF plugin for iPhone/iOS image support
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass  # HEIF support not available, but other formats will work

# Import Object Storage
OBJECT_STORAGE_AVAILABLE = False
ObjectStorageService = None
try:
    from app.utils.object_storage import ObjectStorageService
    OBJECT_STORAGE_AVAILABLE = True
except ImportError:
    pass  # OBJECT_STORAGE_AVAILABLE remains False, ObjectStorageService remains None

class Storage:
    def __init__(self):
        self.backend = settings.STORAGE_BACKEND
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.export_dir = Path(settings.EXPORT_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def save_upload(self, filename: str, content: bytes) -> str:
        """
        Save uploaded file, converting images to PNG format for compatibility.
        This ensures all images work with OpenAI Vision API and PIL processing.
        Automatically corrects phone photo orientation using EXIF data.
        """
        # Try to open as image and convert to PNG
        try:
            # Load image from bytes
            image = Image.open(io.BytesIO(content))
            
            # CRITICAL: Correct orientation from EXIF metadata (fixes rotated phone photos)
            image = ImageOps.exif_transpose(image) or image
            
            # Convert to RGB if needed (PNG doesn't support all modes)
            if image.mode in ('RGBA', 'LA', 'P'):
                # Keep transparency for RGBA
                pass
            elif image.mode not in ('RGB', 'RGBA'):
                image = image.convert('RGB')
            
            # Generate output path with .png extension
            p = self.upload_dir / Path(filename).stem
            p = p.with_suffix('.png')
            
            # Ensure unique filename
            base = p.stem
            i = 1
            while p.exists():
                p = self.upload_dir / f"{base}_{i}.png"
                i += 1
            
            # Save as PNG locally first
            image.save(str(p), 'PNG', optimize=True)
            print(f"[UPLOAD] Converted uploaded image to PNG: {p}")
            
            # Upload to Object Storage for persistent cross-deployment storage
            if OBJECT_STORAGE_AVAILABLE:
                try:
                    storage_service = ObjectStorageService()
                    # Compute storage key using relative path to preserve full directory structure
                    # e.g., "./uploads/file.png" → "uploads/file.png", "media/uploads/file.png" → "media/uploads/file.png"
                    try:
                        # Try to get relative path from parent directory
                        storage_key = str(p.relative_to(self.upload_dir.parent))
                    except (ValueError, AttributeError):
                        # Fallback if relative_to fails or upload_dir has no parent
                        storage_key = f"{self.upload_dir.name}/{p.name}"
                    storage_service.upload_image(str(p), storage_key)
                    print(f"[UPLOAD] Uploaded to Object Storage: {storage_key}")
                    # Note: Local file kept for downstream processing. 
                    # Run periodic cleanup via: rm -rf uploads/* generated/* exports/*
                except Exception as e:
                    print(f"[WARNING] Object Storage upload failed, using local file: {e}")
                    # Continue with local path - don't fail the upload
            else:
                print(f"[UPLOAD] Object Storage unavailable, using local file: {p}")
            
            # Return the original path format (preserves original behavior)
            return str(p)
            
        except Exception as e:
            # If it's not a valid image, raise an error
            raise ValueError(f"Invalid image file: {e}")

    def public_path(self, path: str) -> str:
        # In dev we serve from static mount. In prod, swap to CDN URL.
        return path
