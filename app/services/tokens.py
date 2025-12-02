from PIL import Image, ImageOps, ImageDraw
from pathlib import Path

def circular_token(src_path: str, out_path: str, size: int = 512) -> str:
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    # Handle both Object Storage paths and local file paths
    temp_file = None
    actual_src_path = src_path
    
    if src_path.startswith("/storage/"):
        # Download from Object Storage first
        from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
        if OBJECT_STORAGE_AVAILABLE:
            print(f"[TOKEN] Downloading portrait from Object Storage: {src_path}")
            storage_service = ObjectStorageService()
            storage_key = src_path.replace("/storage/", "")
            image_bytes = storage_service.download_image(storage_key)
            
            # Save to temp file
            temp_file = Path(f"exports/temp_token_source.png")
            temp_file.write_bytes(image_bytes)
            actual_src_path = str(temp_file)
            print(f"[TOKEN] Downloaded to temp file for token generation")
        else:
            raise RuntimeError("Cannot create token - Object Storage not available but portrait uses storage path")
    
    try:
        im = Image.open(actual_src_path).convert("RGBA")
        im = ImageOps.fit(im, (size, size))

        # create circular mask
        mask = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, size, size), fill=255)

        im.putalpha(mask)
        im.save(p)
        print(f"[TOKEN] Created circular token: {p}")
        return str(p)
    finally:
        # Cleanup temp file if we created one
        if temp_file and temp_file.exists():
            temp_file.unlink(missing_ok=True)
