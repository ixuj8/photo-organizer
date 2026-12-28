from io import BytesIO
from PIL import Image
from functions.thumbnail.resize import make_thumbnail

def make_photo(width, height):
    output = BytesIO()
    Image.new("RGB", (width, height), "skyblue").save(output, format="PNG")
    return output.getvalue()

def test_wide_photo_keeps_its_shape():
    result = make_thumbnail(make_photo(1000, 500))
    thumbnail = Image.open(BytesIO(result))
    assert thumbnail.size == (400, 200)
    assert thumbnail.format == "JPEG"

def test_small_photo_keeps_its_size():
    result = make_thumbnail(make_photo(100, 50))
    thumbnail = Image.open(BytesIO(result))
    assert thumbnail.size == (100, 50)
    assert thumbnail.format == "JPEG"
