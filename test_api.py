import requests
import json

url = "http://localhost:8002/predict"
payload = {
    "text": "Urgent hiring for Amazon. Pay registration fee of $50 to join immediately. Click bit.ly/scam link.",
    "source": "WhatsApp"
}

try:
    response = requests.post(url, json=payload)
    print("Status Code:", response.status_code)
    print("Response:", json.dumps(response.json(), indent=2))
except Exception as e:
    print("Error:", e)
