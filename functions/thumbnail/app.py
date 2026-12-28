import os
from urllib.parse import unquote_plus
import boto3
from resize import make_thumbnail
from details import read_details

s3 = boto3.client("s3")
table = boto3.resource("dynamodb").Table(os.environ["PHOTOS_TABLE"])

def lambda_handler(event, context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        photo = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
        thumbnail = make_thumbnail(photo)

        s3.put_object(
            Bucket=os.environ["THUMBNAIL_BUCKET"],
            Key=f"{key}.jpg",
            Body=thumbnail,
            ContentType="image/jpeg",
        )
        table.put_item(
            Item={
                "album": "main",
                "photo_key": key,
                "thumbnail_key": f"{key}.jpg",
                **read_details(photo),
            }
        )
        print(f"Saved a thumbnail and details for {key}")
