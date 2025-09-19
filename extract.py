# extract.py (STARTER — COMPLETE THE TODOs)
import os, json, time
from datetime import datetime, timezone
import requests, boto3
from dotenv import load_dotenv

load_dotenv()

LAT = float(os.getenv("LAT", "45.4042"))
LON = float(os.getenv("LON", "-71.8929"))

OWM_KEY   = os.getenv("OWM_KEY")        # TODO: set in .env if using OWM
WAPI_KEY  = os.getenv("WAPI_KEY")       # TODO: set in .env if using WeatherAPI
S3_BUCKET = os.getenv("S3_BUCKET")      # REQUIRED
SESSION   = os.getenv("SESSION_NAME", "run1")

s3 = boto3.client("s3")

def utcnow_iso():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

def save_local_and_s3(name: str, payload: dict):
    """Save raw JSON locally and to S3 under raw/<session>/."""
    ts = utcnow_iso()
    local = f"{name}_raw_{ts}.json"
    with open(local, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    key = f"raw/{SESSION}/lat{LAT}_lon{LON}/{name}_{ts}.json"
    # TODO: Upload to S3 (Body must be bytes). Print the S3 key on success.

def get_owm():
    """Return dict from OpenWeatherMap current weather (metric units)."""
    # TODO: build URL using LAT, LON, OWM_KEY and units=metric
    # TODO: requests.get(..., timeout=10).json()
    # TODO: return the dict

def get_weatherapi():
    """Return dict from WeatherAPI current endpoint."""
    # TODO: build URL using WAPI_KEY and q=f"{LAT},{LON}"
    # TODO: return the dict

def get_metno():
    """Return dict from MET Norway locationforecast/2.0/compact.
    Hints:
      - Requires a REAL User-Agent header (course/team + contact).
      - Returns a time-series (pick the first element later in your Lambda).
    """
    # TODO: headers = {"User-Agent": "CST-IoT-ETL/1.0 your_email@college.ca"}
    # TODO: construct URL with LAT & LON
    # TODO: return the dict

def main():
    providers = {}
    # TODO: register at least 3 providers in this dict, e.g.:
    # providers["owm"] = get_owm
    # providers["weatherapi"] = get_weatherapi
    # providers["metno"] = get_metno

    for name, fn in providers.items():
        try:
            data = fn()
            # Basic sanity check:
            if not isinstance(data, dict):
                raise ValueError("Expected JSON object")
            save_local_and_s3(name, data)
            print(f"[OK] {name} fetched and saved")
            time.sleep(5)  # every 5 seconds is fina
        except Exception as e:
            print(f"[ERR] {name}: {e}")

if __name__ == "__main__":
    main()
