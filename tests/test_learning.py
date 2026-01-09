from datetime import date, datetime, timezone
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker

from app.models.progress import UserCardProgress
from app.repositories.progress_repository import ProgressRepository


def register_and_auth(client):
    email = f"test-{uuid4().hex}@example.com"
    data = {"email": email, "password": "password", "name": "Test"}
    r = client.post("/api/v1/auth/register", json=data)
    assert r.status_code == 200, r.text
    body = r.json()
    token = body["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return headers, body["user"]["id"]


def create_deck_and_cards(client, headers, cards=None):
    cards = cards or [("one", "jedno"), ("two", "dwa")]

    deck_resp = client.post(
        "/api/v1/decks",
        json={"title": "D1", "source_language": "en", "target_language": "pl"},
        headers=headers,
    )
    assert deck_resp.status_code == 201, deck_resp.text
    deck = deck_resp.json()

    created_cards = []
    for front, back in cards:
        card_resp = client.post(
            f"/api/v1/cards/deck/{deck['id']}",
            json={"front_content": front, "back_content": back},
            headers=headers,
        )
        assert card_resp.status_code == 201, card_resp.text
        created_cards.append(card_resp.json())

    return deck, created_cards


async def add_due_progress(async_engine, user_id, deck_id, cards):
    async_session = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        repo = ProgressRepository(session)
        for idx, card in enumerate(cards, start=1):
            progress = UserCardProgress(
                user_id=user_id,
                card_id=card["id"],
                deck_id=deck_id,
                repetition_count=idx,
                ease_factor=2.5,
                interval=1,
                next_review_at=date.today(),
                last_review_at=datetime.now(timezone.utc),
                total_reviews=idx + 1,
                correct_reviews=idx,
            )
            await repo.create(progress)
        await session.commit()


def test_implicit_repeat_when_no_due(client):
    headers, _ = register_and_auth(client)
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

    for c in body["due_cards"]:
        if c.get("progress"):
            assert c["progress"]["repetition_count"] < 3


def test_learning_session_limits_new_cards(client):
    headers, _ = register_and_auth(client)
    deck, cards = create_deck_and_cards(
        client,
        headers,
        cards=[("one", "jeden"), ("two", "dwa"), ("three", "trzy")],
    )

    r = client.get(f"/api/v1/learning/session/{deck['id']}?new_cards_limit=1", headers=headers)
    assert r.status_code == 200
    body = r.json()

    assert body["total_due"] == 1
    assert len(body["new_cards"]) == 1
    assert len(body["review_cards"]) == 0
    assert len(body["due_cards"]) == 1
    assert body["new_cards"][0]["id"] in {c["id"] for c in cards}
    assert body["new_cards"][0]["progress"] is None


def test_due_count_and_stats_for_due_cards(client, async_engine, event_loop):
    headers, user_id = register_and_auth(client)
    deck, cards = create_deck_and_cards(client, headers)

    event_loop.run_until_complete(add_due_progress(async_engine, user_id, deck["id"], cards))

    due_resp = client.get(f"/api/v1/learning/due-count?deck_id={deck['id']}", headers=headers)
    assert due_resp.status_code == 200
    assert due_resp.json()["due_count"] == len(cards)

    stats_resp = client.get(f"/api/v1/learning/stats/{deck['id']}", headers=headers)
    assert stats_resp.status_code == 200
    stats = stats_resp.json()

    assert stats["total_cards"] == len(cards)
    assert stats["cards_studied"] == len(cards)
    assert stats["cards_remaining"] == 0
    assert stats["due_today"] == len(cards)
    assert stats["total_reviews"] == sum(idx + 1 for idx in range(1, len(cards) + 1))
    assert stats["correct_reviews"] == sum(idx for idx in range(1, len(cards) + 1))
    assert stats["accuracy"] == round(stats["correct_reviews"] / stats["total_reviews"] * 100, 1)
