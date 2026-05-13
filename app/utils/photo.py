from PIL import Image
import os


def optimize_photo(input_path: str, output_path: str, max_width: int = 800, quality: int = 85) -> str:
    """Compress and resize photo for report embedding, return output path."""
    img = Image.open(input_path)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    w, h = img.size
    if w > max_width:
        ratio = max_width / w
        img = img.resize((max_width, int(h * ratio)), Image.LANCZOS)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "JPEG", quality=quality)
    return output_path


def get_photo_size(photo_path: str) -> tuple[int, int]:
    """Return (width, height) of an image in pixels."""
    img = Image.open(photo_path)
    return img.size
