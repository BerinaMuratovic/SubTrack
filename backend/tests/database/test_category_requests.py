"""Tests the category endpoints together with subtrack_test (V3, V4 and V7).

"app" must come before "connection" in each test, so that "connection" is closed before
the rows are deleted.
"""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Connection, Engine, event, text

from app.services.categories import CategoryNameExistsError, create_category
from tests.database.browsers import open_browser
from tests.database.helpers import (
    by_key,
    insert_row,
    read_all_rows,
    subscription_values,
)

ANA = "ana@example.com"
BEN = "ben@example.com"


def create(browser: TestClient, name: str) -> dict[str, Any]:
    response = browser.post("/categories", json={"name": name})
    assert response.status_code == 201
    return response.json()


def test_create_list_rename_and_delete(app: FastAPI) -> None:
    browser = open_browser(app, ANA)
    assert browser.get("/categories").json() == []

    work, music, apps = [create(browser, name) for name in ("work", "Music", "apps")]
    assert browser.get("/categories").json() == [apps, music, work]

    address = f"/categories/{music['id']}"
    renamed = {"id": music["id"], "name": "Zoo"}
    assert browser.patch(address, json={"name": " Zoo "}).json() == renamed
    # A request without any field changes nothing.
    assert browser.patch(address, json={}).json() == renamed
    assert browser.get("/categories").json() == [apps, work, renamed]

    assert browser.delete(address).status_code == 204
    assert browser.get("/categories").json() == [apps, work]


@pytest.mark.parametrize("name", ["Music", "MUSIC"], ids=["same", "capitals"])
def test_duplicate_name_is_refused(
    app: FastAPI, connection: Connection, name: str
) -> None:
    browser = open_browser(app, ANA)
    create(browser, "Music")
    other = create(browser, "Work")
    before = read_all_rows(connection)

    answers = [
        browser.post("/categories", json={"name": name}),
        browser.patch(f"/categories/{other['id']}", json={"name": name}),
    ]

    message = "You already have a category with this name."
    for answer in answers:
        assert (answer.status_code, answer.json()) == (409, {"detail": message})
    assert read_all_rows(connection) == before


def test_capitals_of_the_own_name_can_be_changed(app: FastAPI) -> None:
    browser = open_browser(app, ANA)
    music = create(browser, "music")

    answer = browser.patch(f"/categories/{music['id']}", json={"name": "Music"})

    assert (answer.status_code, answer.json()["name"]) == (200, "Music")


def test_simultaneous_requests_create_one_category(
    app: FastAPI, committing_engine: Engine, connection: Connection
) -> None:
    user_id = open_browser(app, ANA).get("/auth/me").json()["id"]
    both_connected = Barrier(2)

    def try_to_create(name: str) -> str:
        try:
            create_category(committing_engine, user_id, name)
        except CategoryNameExistsError:
            return "refused"
        return "created"

    # Each request opens its connection before one of them continues.
    event.listen(
        committing_engine, "engine_connect", lambda opened: both_connected.wait(3)
    )
    with ThreadPoolExecutor(2) as executor:
        results = sorted(executor.map(try_to_create, ["Music", "MUSIC"]))

    assert results == ["created", "refused"]
    assert len(read_all_rows(connection, ["categories"])) == 1


def test_users_cannot_reach_each_others_categories(
    app: FastAPI, connection: Connection
) -> None:
    ana, ben = open_browser(app, ANA), open_browser(app, BEN)
    hers = create(ana, "Music")
    # Both users can use the same name.
    his = create(ben, "Music")
    missing = create(ben, "Deleted")
    assert ben.delete(f"/categories/{missing['id']}").status_code == 204
    before = read_all_rows(connection)

    assert ana.get("/categories").json() == [hers]
    assert ben.get("/categories").json() == [his]
    for method, body in (("PATCH", {"name": "New"}), ("PATCH", {}), ("DELETE", None)):
        # Another user's category looks exactly like one that does not exist.
        answers = [
            ben.request(method, f"/categories/{category['id']}", json=body)
            for category in (hers, missing)
        ]
        for answer in answers:
            assert answer.status_code == 404
            assert answer.json() == {"detail": "This category does not exist."}
    assert read_all_rows(connection) == before


def test_deleting_a_category_keeps_its_subscriptions(
    app: FastAPI, committing_engine: Engine, connection: Connection
) -> None:
    browser = open_browser(app, ANA)
    user = browser.get("/auth/me").json()
    music, work = create(browser, "Music"), create(browser, "Work")
    with committing_engine.begin() as other_connection:
        in_music, in_work = [
            insert_row(
                other_connection, "subscriptions", subscription_values(user, category)
            )
            for category in (music, work)
        ]

    assert browser.delete(f"/categories/{music['id']}").status_code == 204

    expected = [in_music | {"category_id": None}, in_work]
    assert read_all_rows(connection, ["subscriptions"]) == by_key(
        ("subscriptions", row) for row in expected
    )


def test_every_blank_name_is_refused(app: FastAPI, connection: Connection) -> None:
    """PostgreSQL must not find a name blank that the backend has accepted."""
    browser = open_browser(app, ANA)
    spaces = connection.scalars(
        text(
            "SELECT chr(code) FROM generate_series(1, 65535) AS code "
            "WHERE code NOT BETWEEN 55296 AND 57343 AND chr(code) ~ '[[:space:]]'"
        )
    ).all()

    assert {" ", "\t", "\n"} <= set(spaces)
    for space in spaces:
        answer = browser.post("/categories", json={"name": space})
        assert answer.status_code == 422, f"U+{ord(space):04X}"
