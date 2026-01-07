import pytest
from fastapi import HTTPException

from app.services.auth_service import AuthService
from app.core.config import settings
from app.core.security import hash_password


class DummyRepo:
    def __init__(self, exists=False, user=None):
        self._exists = exists
        self._user = user

    async def exists_by_email(self, email: str):
        return self._exists

    async def create(self, user):
        return self._user or user

    async def get_by_email(self, email: str):
        return self._user


@pytest.fixture(autouse=True)
def ensure_jwt_secret():
    settings.JWT_SECRET = "testsecret"


def test_register_conflict(monkeypatch):
    # Simulate existing email
    dummy_repo = DummyRepo(exists=True)

    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: dummy_repo)

    svc = AuthService(db=None)

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.register(type("D", (), {"email": "x@x.com", "password": "p", "name": "n", "language_preference": "en"})())
        assert exc.value.status_code == 409

    import asyncio

    asyncio.run(run())


def test_register_success(monkeypatch):
    created_user = type("U", (), {
        "id": "u1",
        "email": "new@example.com",
        "name": "New",
        "role": "user",
        "plan_type": "free",
        "language_preference": "en",
        "features_enabled": [],
        "limits": {}
    })

    dummy_repo = DummyRepo(exists=False, user=created_user)
    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: dummy_repo)

    svc = AuthService(db=None)

    async def run():
        user, token = await svc.register(type("D", (), {"email": "new@example.com", "password": "p1", "name": "n", "language_preference": "en"})())
        assert user.email == "new@example.com"
        assert isinstance(token, str) and len(token) > 10

    import asyncio

    asyncio.run(run())


def test_login_wrong_password(monkeypatch):
    # Repo returns user with a valid bcrypt hash that won't match the provided password
    user = type(
        "U",
        (),
        {
            "id": "u2",
            "email": "a@b.com",
            "hashed_password": hash_password("correct-password"),
            "is_active": True,
        },
    )

    class RepoWrongPass(DummyRepo):
        async def get_by_email(self, email: str):
            return user

    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: RepoWrongPass())

    svc = AuthService(db=None)

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.login(type("D", (), {"email": "a@b.com", "password": "wrong"})())
        assert exc.value.status_code == 401

    import asyncio

    asyncio.run(run())