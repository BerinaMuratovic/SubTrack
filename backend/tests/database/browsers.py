"""Opens browsers with a logged-in user for the tests of the endpoints."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

PASSWORD = "a long test phrase"


def open_browser(app: FastAPI, email: str) -> TestClient:
    """Register a new user. The browser keeps the login cookie."""
    browser = TestClient(app)
    response = browser.post(
        "/auth/register", json={"email": email, "password": PASSWORD}
    )
    assert response.status_code == 201
    return browser
