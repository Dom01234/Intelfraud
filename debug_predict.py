import requests
import json

url = "http://localhost:8001/predict"
payload = {
    "text": "Urgent hiring for Amazon. Pay registration fee of $50 to join immediately. Click bit.ly/scam link.",
    "source": "WhatsApp"
}

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")
