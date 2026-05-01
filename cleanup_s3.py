import boto3
import os
from datetime import datetime, timezone, timedelta

# Read from environment variables
AWS_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
AWS_REGION = os.getenv('AWS_DEFAULT_REGION', 'ap-south-1')

# Create session using env vars
session = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

s3 = session.client('s3')

DAYS_THRESHOLD = 90

def get_old_objects(bucket_name):
    old_objects = []
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=DAYS_THRESHOLD)

    paginator = s3.get_paginator('list_objects_v2')

    for page in paginator.paginate(Bucket=bucket_name):
        if 'Contents' in page:
            for obj in page['Contents']:
                if obj['LastModified'] < cutoff_date:
                    old_objects.append(obj['Key'])

    return old_objects

def delete_objects(bucket_name, objects):
    if not objects:
        return

    print(f"Deleting {len(objects)} objects from {bucket_name}")

    for i in range(0, len(objects), 1000):
        chunk = objects[i:i+1000]

        s3.delete_objects(
            Bucket=bucket_name,
            Delete={'Objects': [{'Key': key} for key in chunk]}
        )

def main():
    buckets = s3.list_buckets()['Buckets']

    for bucket in buckets:
        bucket_name = bucket['Name']
        print(f"Scanning bucket: {bucket_name}")

        old_objects = get_old_objects(bucket_name)

        if old_objects:
            delete_objects(bucket_name, old_objects)
        else:
            print(f"No old objects in {bucket_name}")

if __name__ == "__main__":
    main()
