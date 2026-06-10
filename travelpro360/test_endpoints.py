import requests
session = requests.Session()
BASE_URL = "http://127.0.0.1:5000"


def test_url(url, method="GET", data=None):
    if method == "GET":
        r = session.get(BASE_URL + url)
    else:
        r = session.post(BASE_URL + url, data=data)
    print(f"{method} {url} -> {r.status_code}")


print("--- Unauthenticated ---")
test_url("/")
test_url("/auth/login")
test_url("/dashboard")
print("\n--- Login ---")
r = session.post(BASE_URL + "/auth/login", data={"email": "admin@yatraverse.com", "password": "admin123"})
print(f"Login -> {r.status_code} (URL: {r.url})")
print("\n--- Authenticated ---")
test_url("/")
test_url("/dashboard")
test_url("/bookings/")
test_url("/notifications/")
