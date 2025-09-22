# lambda_handler.py (STARTER — COMPLETE THE TODOs)
import os, json, re
from datetime import datetime, timezone
import boto3

s3 = boto3.client("s3")
ddb = boto3.resource("dynamodb")
DDB_TABLE = os.getenv("DDB_TABLE")

# Optional: pre-compile any regex you want for extracting lat/lon from key
LATLON_RE = re.compile(r".*lat(?P<lat>-?\d+(\.\d+)?)_lon(?P<lon>-?\d+(\.\d+)?).*")

def _iso_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def _observed_from_unix(u):
    # TODO: convert Unix seconds to ISO-8601 UTC; fallback to _iso_now()
    ...

def _observed_from_local_str(s):
    # TODO: if provider returns local "YYYY-MM-DD HH:MM" convert to ISO-8601 UTC
    # (OK to assume local ~= UTC for lab simplicity if you document it)
    ...

def _detect_provider(payload: dict) -> str | None:
    # TODO: implement naive detection rules, e.g.:
    # if "main" in payload and "wind" in payload: return "owm"
    # elif "current" in payload and "location" in payload: return "weatherapi"
    # elif "properties" in payload and "timeseries" in payload["properties"]: return "metno"
    # elif ... (open-meteo)
    return None

def _extract_latlon_from_payload(provider: str, payload: dict, key: str) -> tuple[float, float]:
    # TODO: prefer reading from payload if present; else fallback to parsing S3 key via LATLON_RE
    return (0.0, 0.0)

def _normalize(provider: str, payload: dict, src_uri: str, lat: float, lon: float) -> dict:
    """Return a dict that matches YOUR canonical schema.
    REQUIRED FIELDS: provider, observed_at (ISO UTC), location{lat,lon},
                     temp_c, wind_m_s, pressure_hpa, humidity_pct, condition, source_ref
    """
    out = {
        "provider": provider,
        "source_ref": src_uri,
        "location": {"lat": lat, "lon": lon},
        # TODO: fill remaining fields in each branch below.
    }

    if provider == "owm":
        # TODO: map payload["main"]["temp"] (assuming metric); wind["speed"] is m/s; pressure in hPa; humidity %
        # TODO: observed_at from payload["dt"] (unix)
        # TODO: condition from payload["weather"][0]["main"] (if present)
        pass

    elif provider == "weatherapi":
        # TODO: map current.temp_c; wind_kph -> wind_m_s; pressure_mb -> hPa; humidity
        # TODO: observed_at from current.last_updated (local string)
        # TODO: condition from current.condition.text
        pass

    elif provider == "metno":
        # TODO: pick first timeseries item; map instant.details fields (m/s, hPa, %, °C)
        # TODO: observed_at is already ISO-8601; you may pass-through
        pass

    elif provider == "open-meteo":
        # TODO: handle array-style hourly or current; choose a consistent approach
        pass

    # Optional: validate required fields present and types sensible
    return out

def _put_ddb(item: dict):
    # If using DynamoDB, compute pk/sk (students decide the model)
    # EXAMPLE MODEL (you may change in your report):
    # pk = f"{item['observed_at']}#{item['location']['lat']:.4f}#{item['location']['lon']:.4f}"
    # sk = item['provider']
    # TODO: implement table.put_item(...)
    ...

def _put_curated_s3(item: dict, bucket: str):
    # If using S3 curated/, build a curated key based on date/provider
    # TODO: put_object Body=json.dumps(item).encode("utf-8")
    ...

def handler(event, context):
    for rec in event.get("Records", []):
        bucket = rec["s3"]["bucket"]["name"]
        key    = rec["s3"]["object"]["key"]
        obj = s3.get_object(Bucket=bucket, Key=key)
        payload = json.loads(obj["Body"].read().decode("utf-8"))
        src_uri = f"s3://{bucket}/{key}"

        provider = _detect_provider(payload)
        if not provider:
            # TODO: log/skip
            continue

        lat, lon = _extract_latlon_from_payload(provider, payload, key)
        item = _normalize(provider, payload, src_uri, lat, lon)

        # Choose ONE sink (DDB or curated S3)
        if DDB_TABLE:
            _put_ddb(item)
        else:
            _put_curated_s3(item, bucket)

    return {"ok": True}
