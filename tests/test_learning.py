import pytest
from app.core.config import settings


def register_and_auth(client):
    # Register a user
    data = {"email": "test@example.com", "password": "password", "name": "Test"}
    r = client.post("/api/v1/auth/register", json=data)
    assert r.status_code == 200
    body = r.json()
    token = body["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return headers


def create_deck_and_cards(client, headers):
    import time

    r = None
    for _ in range(3):
        r = client.post(
            "/api/v1/decks",
            json={"title": "D1", "source_language": "en", "target_language": "pl"},
            headers=headers,
        )
        if r.status_code == 201:
            break
        time.sleep(0.02)

    if not r or r.status_code != 201:
        raise AssertionError(f"Creating deck failed: {r.status_code} {r.text}")

    deck = r.json()

    # create two cards
    card1 = client.post(
        f"/api/v1/cards/deck/{deck['id']}", json={"front_content": "one", "back_content": "jedno"}, headers=headers
    )
    if card1.status_code != 201:
        raise AssertionError(f"Creating card1 failed: {card1.status_code} {card1.text}")
    card2 = client.post(
        f"/api/v1/cards/deck/{deck['id']}", json={"front_content": "two", "back_content": "dwa"}, headers=headers
    )
    if card2.status_code != 201:
        raise AssertionError(f"Creating card2 failed: {card2.status_code} {card2.text}")
    return deck, [card1.json(), card2.json()]


def test_implicit_repeat_when_no_due(client):
    headers = register_and_auth(client)
    deck, cards = create_deck_and_cards(client, headers)

    # Verify token works (user should be present)
    r = client.get("/api/v1/auth/me", headers=headers)
    assert r.status_code == 200, r.text

    # Review each card once with perfect grade so next_review_at will be at least tomorrow
    for c in cards:
        r = client.post("/api/v1/learning/review", json={"card_id": c["id"], "grade": 5}, headers=headers)
        assert r.status_code == 200

    # Now there should be no due cards (they are scheduled for tomorrow), and no new cards
    r = client.get(f"/api/v1/learning/session/{deck['id']}", headers=headers)
    assert r.status_code == 200
    body = r.json()

    # We expect fallback to include the cards because repetition_count < 3
    assert body["total_due"] >= 2
    ids = {c["id"] for c in body["due_cards"]}
    assert {cards[0]["id"], cards[1]["id"]}.issubset(ids)

    # Verify progress info exists and repetition_count is less than threshold
    for c in body["due_cards"]:
        if c.get("progress"):
            assert c["progress"]["repetition_count"] < 3


def create_deck_and_cards(client, headers):
    import time

    r = None
    for _ in range(3):
        r = client.post(
            "/api/v1/decks",
            json={"title": "D1", "source_language": "en", "target_language": "pl"},
            headers=headers,
        )
        if r.status_code == 201:
            break
        time.sleep(0.02)

    if not r or r.status_code != 201:
        raise AssertionError(f"Creating deck failed: {r.status_code} {r.text}")

    deck = r.json()

    # create two cards
    card1 = client.post(
        f"/api/v1/cards/deck/{deck['id']}", json={"front_content": "one", "back_content": "jedno"}, headers=headers
    )
    if card1.status_code != 201:
        raise AssertionError(f"Creating card1 failed: {card1.status_code} {card1.text}")
    card2 = client.post(
        f"/api/v1/cards/deck/{deck['id']}", json={"front_content": "two", "back_content": "dwa"}, headers=headers
    )
    if card2.status_code != 201:
        raise AssertionError(f"Creating card2 failed: {card2.status_code} {card2.text}")
    return deck, [card1.json(), card2.json()]


def test_implicit_repeat_when_no_due(client):
    headers = register_and_auth(client)
    deck, cards = create_deck_and_cards(client, headers)

    # Verify token works (user should be present)
    r = client.get("/api/v1/auth/me", headers=headers)
    assert r.status_code == 200, r.text

    # Review each card once with perfect grade so next_review_at will be at least tomorrow
    for c in cards:
        r = client.post("/api/v1/learning/review", json={"card_id": c["id"], "grade": 5}, headers=headers)
        assert r.status_code == 200

    # Now there should be no due cards (they are scheduled for tomorrow), and no new cards
    r = client.get(f"/api/v1/learning/session/{deck['id']}", headers=headers)
    assert r.status_code == 200
    body = r.json()

    # We expect fallback to include the cards because repetition_count < 3
    assert body["total_due"] >= 2
    ids = {c["id"] for c in body["due_cards"]}
    assert {cards[0]["id"], cards[1]["id"]}.issubset(ids)

    # Verify progress info exists and repetition_count is less than threshold
    for c in body["due_cards"]:
        if c.get("progress"):
            assert c["progress"]["repetition_count"] < 3
