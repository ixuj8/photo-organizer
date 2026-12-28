import json
import os
import boto3
from boto3.dynamodb.conditions import Key
from botocore.config import Config

s3 = boto3.client("s3", config=Config(s3={"addressing_style": "virtual"}))
table = boto3.resource("dynamodb").Table(os.environ["PHOTOS_TABLE"])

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

def lambda_handler(event, context):
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"photos": list_photos()}),
    }
