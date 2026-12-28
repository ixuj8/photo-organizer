import json
import os
import boto3
import hmac
from boto3.dynamodb.conditions import Key
from botocore.config import Config
from datetime import UTC, datetime
from uuid import uuid4

s3 = boto3.client("s3", config=Config(s3={"addressing_style": "virtual"}))
table = boto3.resource("dynamodb").Table(os.environ["PHOTOS_TABLE"])

FILE_TYPES = {"image/jpeg": "jpg", "image/png": "png"}
MAX_BYTES = 10 * 1024 * 1024

def list_photos():
    result = table.query(
        KeyConditionExpression=Key("album").eq("main"),
        ScanIndexForward=False,
        Limit=50,
    )

    photos = []
    for item in result["Items"]:
        thumbnail_url = s3.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": os.environ["THUMBNAIL_BUCKET"],
                "Key": item["thumbnail_key"],
            },
            ExpiresIn=3600,
        )
        photos.append(
            {
                "name": item["photo_key"],
                "width": int(item["width"]),
                "height": int(item["height"]),
                "size_bytes": int(item["size_bytes"]),
                "taken_at": item["taken_at"],
                "thumbnail_url": thumbnail_url,
            }
        )
    return photos

def create_upload(content_type):
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H-%M-%S")
    key = f"{now}-{uuid4().hex[:8]}.{FILE_TYPES[content_type]}"

    return s3.generate_presigned_post(
        Bucket=os.environ["ORIGINALS_BUCKET"],
        Key=key,
        Fields={"Content-Type": content_type},
        Conditions=[
            {"Content-Type": content_type},
            ["content-length-range", 1, MAX_BYTES],
        ],
        ExpiresIn=300,
    )

def respond(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }

def code_is_correct(event):
    sent = event["headers"].get("x-upload-code", "")
    return hmac.compare_digest(sent.encode(), os.environ["UPLOAD_CODE"].encode())

def lambda_handler(event, context):
    if event["routeKey"] == "GET /photos":
        return respond(200, {"photos": list_photos()})

    if not code_is_correct(event):
        return respond(401, {"error": "Wrong upload code"})

    content_type = json.loads(event["body"]).get("content_type")
    if content_type not in FILE_TYPES:
        return respond(400, {"error": "Only JPEG and PNG photos are currently supported"})

    return respond(200, {"upload": create_upload(content_type)})
