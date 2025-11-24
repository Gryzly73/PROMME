import os
import sys
import requests
from pathlib import Path

try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)
except:
    pass

API_KEY = os.getenv("HEDRA_API_KEY")

HEADERS = {"Authorization": f"Bearer {API_KEY}"}

BASE = "https://api.hedra.com"

ENDPOINTS = [
    "/media/upload",
    "/media",
    "/assets",
    "/assets/upload",
    "/web-app/public/assets",
    "/upload",
]

def test_endpoint(path):
    file = open(path, "rb")

    for ep in ENDPOINTS:
        url = BASE + ep
        print(f"\n🔎 Testing: {url}")

        try:
            r = requests.post(url, headers=HEADERS, files={"file": file})
            print(f"→ Status: {r.status_code}")
            print(f"→ Body: {r.text[:200]}")

        except Exception as e:
            print(f"⚠️ Error: {e}")

        file.seek(0)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python endpoint_scan.py path.jpg")
        sys.exit(1)

    test_endpoint(sys.argv[1])
