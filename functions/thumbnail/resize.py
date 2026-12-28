from io import BytesIO
from PIL import Image, ImageOps

def make_thumbnail(data: bytes, max_size: int = 400) -> bytes:
    with Image.open(BytesIO(data)) as image:
        image = ImageOps.exif_transpose(image)
        image.thumbnail((max_size, max_size))
        output = BytesIO()
        image.convert("RGB").save(output, format="JPEG", quality=85)
        return output.getvalue()
