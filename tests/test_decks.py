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

    async def has_user_deck_with_source(self, user_id: str, source_deck_id: str):
        return False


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


def test_create_deck_success(monkeypatch):
    created = type("Deck", (), {"id": "dnew", "owner_id": "user1", "title": "x"})
    repo = DummyDeckRepo(count=0, deck=created)

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: repo)
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    async def run():
        deck = await svc.create_deck("user1", type("D", (), {"title": "x", "description": "", "deck_type": "basic", "source_language": "en", "target_language": "pl", "is_public": False})(), {"max_decks": 10})
        assert deck.id == "dnew"
        assert deck.owner_id == "user1"

    import asyncio

    asyncio.run(run())


def test_create_official_deck(monkeypatch):
    created = type("Deck", (), {"id": "doff", "owner_id": None, "is_official": True})
    class Repo(DummyDeckRepo):
        async def create(self, deck):
            return created

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: Repo())
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    async def run():
        deck = await svc.create_official_deck(type("D", (), {"title": "o", "description": "", "deck_type": "official", "source_language": "en", "target_language": "pl"})())
        assert deck.is_official is True
        assert deck.owner_id is None

    import asyncio

    asyncio.run(run())


def test_get_deck_not_found(monkeypatch):
    class Repo(DummyDeckRepo):
        async def get_by_id(self, deck_id: str):
            return None

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: Repo())
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.get_deck("missing", "user1")
        assert exc.value.status_code == 404

    import asyncio

    asyncio.run(run())


def test_get_deck_access_denied(monkeypatch):
    deck = type("Deck", (), {"id": "d1", "is_official": False, "is_public": False, "owner_id": "other"})
    class Repo(DummyDeckRepo):
        async def get_by_id(self, deck_id: str):
            return deck

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: Repo())
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.get_deck("d1", "me")
        assert exc.value.status_code == 403

    import asyncio

    asyncio.run(run())


def test_get_user_decks_and_count(monkeypatch):
    decks_list = [type("Deck", (), {"id": "d1"}), type("Deck", (), {"id": "d2"})]
    class Repo(DummyDeckRepo):
        async def get_user_decks(self, user_id, limit, skip):
            return decks_list

        async def count_user_decks(self, user_id: str):
            return len(decks_list)

    repo = Repo()
    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: repo)
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    async def run():
        ds, total = await svc.get_user_decks("user1")
        assert total == 2
        assert len(ds) == 2

    import asyncio

    asyncio.run(run())


def test_update_and_delete_deck(monkeypatch):
    deck = type("Deck", (), {"id": "d1", "owner_id": "user1", "title": "old", "is_public": False, "is_official": False})

    class Repo(DummyDeckRepo):
        async def get_by_id(self, deck_id: str):
            return deck

        async def update(self, deck_id: str, update):
            return type("Deck", (), {"id": deck_id, "owner_id": "user1", "title": update.get("title")})

        async def delete(self, deck_id: str):
            return True

    class CardRepo(DummyCardRepo):
        def __init__(self):
            self.deleted_for = None

        async def delete_by_deck(self, deck_id: str):
            self.deleted_for = deck_id
            return True

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: Repo())
    card_repo = CardRepo()
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: card_repo)

    svc = DeckService(db=None)

    async def run():
        # update
        u = await svc.update_deck("d1", "user1", type("D", (), {"model_dump": lambda self, exclude_unset=True: {"title": "new"}})())
        assert u.title == "new"

        # delete
        ok = await svc.delete_deck("d1", "user1")
        assert ok is True
        assert card_repo.deleted_for == "d1"

    import asyncio

    asyncio.run(run())


def test_update_and_delete_forbidden(monkeypatch):
    deck = type("Deck", (), {"id": "d2", "owner_id": "other", "title": "old", "is_public": False, "is_official": False})

    class Repo(DummyDeckRepo):
        async def get_by_id(self, deck_id: str):
            return deck

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: Repo())
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: DummyCardRepo())

    svc = DeckService(db=None)

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.update_deck("d2", "me", type("D", (), {"model_dump": lambda self, exclude_unset=True: {"title": "new"}})())
        assert exc.value.status_code == 403

        with pytest.raises(HTTPException) as exc2:
            await svc.delete_deck("d2", "me")
        assert exc2.value.status_code == 403

    import asyncio

    asyncio.run(run())


def test_copy_deck_success_with_cards(monkeypatch):
    original = type(
        "Deck",
        (),
        {
            "id": "dsrc",
            "is_official": False,
            "is_public": True,
            "owner_id": None,
            "title": "Src",
            "description": "desc",
            "deck_type": "basic",
            "source_language": "en",
            "target_language": "pl",
        },
    )

    card1 = type("C", (), {"front_content": "f1", "back_content": "b1", "image_path": None, "audio_path": None, "extra_data": {},})
    card2 = type("C", (), {"front_content": "f2", "back_content": "b2", "image_path": None, "audio_path": None, "extra_data": {},})

    class Repo(DummyDeckRepo):
        async def get_by_id(self, deck_id: str):
            return original

        async def create(self, deck):
            # simulate new deck id
            deck.id = "dnew"
            deck.card_count = 0
            return deck

        async def increment_card_count(self, deck_id: str, n: int):
            return True

    class CardRepo(DummyCardRepo):
        def __init__(self):
            self.created = None

        async def get_by_deck(self, deck_id: str):
            return [card1, card2]

        async def create_many(self, cards):
            self.created = cards
            return cards

    monkeypatch.setattr("app.services.deck_service.DeckRepository", lambda db: Repo())
    monkeypatch.setattr("app.services.deck_service.FlashcardRepository", lambda db: CardRepo())

    svc = DeckService(db=None)

    async def run():
        new = await svc.copy_deck("dsrc", "userx", {"max_decks": 10})
        assert new.id == "dnew"
        assert hasattr(new, "card_count") and new.card_count == 2

    import asyncio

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