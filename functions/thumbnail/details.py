from io import BytesIO
from PIL import Image, ImageOps

EXIF_SECTION = 0x8769
DATE_TAKEN = 0x9003

def read_details(data: bytes) -> dict:
    with Image.open(BytesIO(data)) as image:
        taken_at = image.getexif().get_ifd(EXIF_SECTION).get(DATE_TAKEN)
        width, height = ImageOps.exif_transpose(image).size

    return {
        "width": width,
        "height": height,
        "size_bytes": len(data),
        "taken_at": taken_at,
    }
