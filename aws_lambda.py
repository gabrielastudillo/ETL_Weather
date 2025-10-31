import json, os, urllib.request
import boto3

s3 = boto3.client('s3')

TB_HOST = os.environ.get('TB_HOST')            # e.g., https://tb.example.edu
TB_TOKEN = os.environ.get('TB_TOKEN')          # ThingsBoard device token

def post_to_tb(payload: dict):
    url = f"{TB_HOST}/api/v1/{TB_TOKEN}/telemetry"
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status

def lambda_handler(event, context):
    # 1) Extract bucket/key from S3 event
    record = event["Records"][0]
    bucket = record["s3"]["bucket"]["name"]
    key    = record["s3"]["object"]["key"]

    # 2) Download object and parse JSON
    obj = s3.get_object(Bucket=bucket, Key=key)
    body = obj["Body"].read().decode("utf-8")
    msg  = json.loads(body)

    # 3) Build telemetry (ensure numeric types)
    telemetry = {
        "temperature": float(msg.get("temperature", 0)),
        "humidity":    float(msg.get("humidity", 0)),
        "pressure":    float(msg.get("pressure", 0)),
        "light":       float(msg.get("light", 0)),
        # Optional: include ts from rule to set server-ts in TB via attributes/telemetry API variants
    }

    # 4) Send to ThingsBoard
    status = post_to_tb(telemetry)

    return {"statusCode": status, "body": f"Forwarded to TB: {telemetry}"}
