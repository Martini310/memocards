import pytest
from fastapi import HTTPException

from app.services.deck_service import DeckService


class DummyDeckRepo:
    def __init__(self, count=0, deck=None):
        self._count = count
        self._deck = deck

    async def count_user_decks(self, user_id: str):
        return self._count

    async def create(self, deck):
        return self._deck or deck

    async def get_by_id(self, deck_id: str):
        return self._deck

    async def get_official_decks(self):
        return []

    async def get_public_decks(self, limit, skip):
        return []

    async def update(self, deck_id: str, update):
        return self._deck

    async def delete(self, deck_id: str):
        return True

    async def increment_card_count(self, deck_id: str, n: int):
        return True


class DummyCardRepo:
    async def delete_by_deck(self, deck_id: str):
        return True

    async def get_by_deck(self, deck_id: str):
        return []

    async def create_many(self, cards):
        return cards


def test_create_deck_limit_exceeded(monkeypatch):
    # Simulate user at limit
    dummy_deck_repo = DummyDeckRepo(count=10)

    def _deck_repo(db):
        return dummy_deck_repo

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: _deck_repo(db))
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    import asyncio

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.create_deck("user1", type("D", (), {"title": "x"})(), {"max_decks": 10})
        assert exc.value.status_code == 403

    asyncio.run(run())


def test_copy_deck_not_public_or_official(monkeypatch):
    # Original deck not public/official
    original = type(
        "Deck",
        (),
        {
            "id": "d1",
            "is_official": False,
            "is_public": False,
            "owner_id": None,  # explicit owner to match service expectations
        },
    )

    class DummyRepoFetch(DummyDeckRepo):
        async def get_by_id(self, deck_id: str):
            return original

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: DummyRepoFetch())
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    import asyncio

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.copy_deck("d1", "user1", {"max_decks": 10})
        assert exc.value.status_code == 403

    asyncio.run(run())