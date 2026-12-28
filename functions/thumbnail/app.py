import os
from urllib.parse import unquote_plus
import boto3
from resize import make_thumbnail

s3 = boto3.client("s3")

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
        print(f"Saved a thumbnail for {key}")
