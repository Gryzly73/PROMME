import os
import requests

API_KEY = os.getenv("HEDRA_API_KEY")

def test_upload(path):
    url = "https://api.hedra.com/web-app/public/assets"
    print("Testing upload:", url)

    with open(path, "rb") as f:
        resp = requests.post(
            url,
            headers={"X-API-Key": API_KEY},
            files={"file": f}
        )

    print("Status:", resp.status_code)
    print("Body:", resp.text)

test_upload("Anna.jpg")
