import requests
session = requests.Session()
BASE_URL = "http://127.0.0.1:5000"


def test_url(url, method="GET", data=None):
    if method == "GET":
        r = session.get(BASE_URL + url)
    else:
        r = session.post(BASE_URL + url, data=data)
    print(f"{method} {url} -> {r.status_code}")


print("\n--- Login ---")
r = session.post(BASE_URL + "/auth/login", data={"email": "admin@yatraverse.com", "password": "admin123"})
print(f"Login -> {r.status_code} (URL: {r.url})")
print("\n--- Testing Operations Pages ---")
test_url("/dashboard")
test_url("/guides/")
test_url("/guides/add")
test_url("/tours/")
test_url("/tours/add")
test_url("/guide_payments/")
test_url("/guide_payments/add")
