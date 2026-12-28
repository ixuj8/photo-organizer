from io import BytesIO
from PIL import Image
from functions.thumbnail.details import read_details

def make_photo(date_taken=None):
    image = Image.new("RGB", (1000, 500), "skyblue")
    exif = image.getexif()
    if date_taken:
        exif.get_ifd(0x8769)[0x9003] = date_taken
    output = BytesIO()
    image.save(output, format="JPEG", exif=exif)
    return output.getvalue()

def test_reads_size_and_date():
    data = make_photo("2026:12:25 14:30:00")
    assert read_details(data) == {
        "width": 1000,
        "height": 500,
        "size_bytes": len(data),
        "taken_at": "2026:12:25 14:30:00",
    }

def test_reads_size_no_date():
    data = make_photo(None)
    assert read_details(data) == {
        "width": 1000,
        "height": 500,
        "size_bytes": len(data),
        "taken_at": None,
    }
