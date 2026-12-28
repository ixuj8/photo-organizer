import os
import sys
import requests

api_url, photo_path = sys.argv[1:]

response = requests.post(
    f"{api_url}/uploads",
    json={"content_type": "image/png"},
    headers={"x-upload-code": os.environ["UPLOAD_CODE"]},
)
print("API:", response.status_code)
response.raise_for_status()

upload = response.json()["upload"]
with open(photo_path, "rb") as photo:
    result = requests.post(upload["url"], data=upload["fields"], files={"file": photo})
print("S3:", result.status_code)
