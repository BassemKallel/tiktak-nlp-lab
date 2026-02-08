import requests
import sys

# Test client implementation
def test_api():
    url = "http://127.0.0.1:8000/predict"
    test_cases = [
        "b9adeh hedha?",
        "nheb n3adi commande",
        "slm",
        "wino commande?"
    ]

    print(f"Testing API at {url}...")
    
    for text in test_cases:
        try:
            resp = requests.post(url, json={"text": text})
            if resp.status_code == 200:
                data = resp.json()
                print(f"✅ '{text}' -> {data['label']} ({data['score']:.4f})")
            else:
                print(f"❌ '{text}' -> Error {resp.status_code}: {resp.text}")
        except Exception as e:
            print(f"❌ Connection Failed: {e}")

if __name__ == "__main__":
    test_api()
