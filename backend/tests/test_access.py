"""Checks that every endpoint of the application needs a login (V7).

The test finds the endpoints itself. A new endpoint without protection therefore makes
it fail. Add an endpoint to PUBLIC only if everybody may use it.
"""

import re

import pytest
from fastapi import APIRouter, FastAPI
from fastapi.routing import iter_route_contexts
from fastapi.testclient import TestClient

from app import dependencies

PUBLIC = {
    ("GET", "/health"),
    ("POST", "/auth/register"),
    ("POST", "/auth/login"),
    ("POST", "/auth/logout"),
    # The API documentation, which FastAPI adds.
    ("GET", "/docs"),
    ("GET", "/docs/oauth2-redirect"),
    ("GET", "/redoc"),
    ("GET", "/openapi.json"),
}


def find_endpoints(app: FastAPI) -> set[tuple[str, str]]:
    """Return the method and path of every endpoint, including hidden ones."""
    endpoints = set()
    for route in iter_route_contexts(app.routes):
        assert route.methods, f"{route.path} is of a kind that this test cannot check"
        # HEAD belongs to GET and returns the same answer without the content.
        endpoints |= {(method, route.path) for method in route.methods - {"HEAD"}}
    return endpoints


def find_open_endpoints(app: FastAPI, cookie: str | None) -> set[tuple[str, str]]:
    """Return the endpoints that do not answer with 401."""
    # An error in a public endpoint does not matter here. It is not a 401 either.
    browser = TestClient(app, raise_server_exceptions=False)
    headers = {} if cookie is None else {"Cookie": f"subtrack_session={cookie}"}
    return {
        (method, path)
        for method, path in find_endpoints(app)
        if browser.request(
            method, re.sub(r"\{.+?\}", "1", path), headers=headers
        ).status_code
        != 401
    }


@pytest.mark.parametrize("cookie", [None, "unknown"], ids=["no-cookie", "unknown"])
def test_only_the_public_endpoints_work_without_a_login(
    cookie: str | None, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(dependencies, "find_account", lambda engine, token: None)

    assert find_open_endpoints(client.app, cookie) == PUBLIC


def test_new_endpoint_without_protection_is_found(client: TestClient) -> None:
    """Without this, the test above could overlook endpoints without failing."""
    router = APIRouter(prefix="/new")
    router.add_api_route("/{number}", lambda number: number, methods=["PUT"])
    router.add_api_route("/hidden", lambda: None, include_in_schema=False)
    client.app.include_router(router)

    new = {("PUT", "/new/{number}"), ("GET", "/new/hidden")}
    assert find_open_endpoints(client.app, None) == PUBLIC | new
