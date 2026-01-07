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

    async def get_by_id(self, id: str):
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

def test_login_success(monkeypatch):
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

    class RepoGood(DummyRepo):
        async def get_by_email(self, email: str):
            return user

    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: RepoGood())

    svc = AuthService(db=None)

    async def run():
        u, token = await svc.login(type("D", (), {"email": "a@b.com", "password": "correct-password"})())
        assert u.email == "a@b.com"
        assert isinstance(token, str) and len(token) > 10

    import asyncio

    asyncio.run(run())


def test_login_inactive(monkeypatch):
    user = type(
        "U",
        (),
        {
            "id": "u4",
            "email": "inactive@e.com",
            "hashed_password": hash_password("pw"),
            "is_active": False,
        },
    )

    class RepoInactive(DummyRepo):
        async def get_by_email(self, email: str):
            return user

    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: RepoInactive())

    svc = AuthService(db=None)

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.login(type("D", (), {"email": "inactive@e.com", "password": "pw"})())
        assert exc.value.status_code == 403

    import asyncio

    asyncio.run(run())


def test_refresh_success(monkeypatch):
    from datetime import datetime, timedelta, timezone

    expires = datetime.now(timezone.utc) + timedelta(hours=1)

    rt = type("RT", (), {"id": "rt1", "user_id": "u3", "revoked": False, "expires_at": expires})

    class DummyRefreshRepo:
        def __init__(self):
            self.revoked_id = None
            self.created = None

        async def get_by_hash(self, h):
            return rt

        async def revoke(self, id):
            self.revoked_id = id
            return True

        async def create(self, rt_obj):
            self.created = rt_obj
            return rt_obj

    user = type("U", (), {"id": "u3", "email": "r@r.com"})

    monkeypatch.setattr("app.services.auth_service.RefreshTokenRepository", lambda db: DummyRefreshRepo())
    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: DummyRepo(user=user))

    svc = AuthService(db=None)

    async def run():
        u, access, new_refresh = await svc.refresh("sometoken")
        assert u.email == "r@r.com"
        assert isinstance(access, str) and len(access) > 10
        assert isinstance(new_refresh, str) and len(new_refresh) > 10

    import asyncio

    asyncio.run(run())


def test_refresh_invalid(monkeypatch):
    class EmptyRefreshRepo:
        async def get_by_hash(self, h):
            return None

    monkeypatch.setattr("app.services.auth_service.RefreshTokenRepository", lambda db: EmptyRefreshRepo())
    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: DummyRepo())

    svc = AuthService(db=None)

    async def run():
        with pytest.raises(HTTPException) as exc:
            await svc.refresh("badtoken")
        assert exc.value.status_code == 401

    import asyncio

    asyncio.run(run())


def test_revoke_refresh_token(monkeypatch):
    class NoTokenRepo:
        async def get_by_hash(self, h):
            return None

    class TokenRepo:
        def __init__(self):
            self.revoked_for = None

        async def get_by_hash(self, h):
            return type("RT", (), {"id": "rtx"})

        async def revoke(self, id):
            self.revoked_for = id
            return True

    monkeypatch.setattr("app.services.auth_service.RefreshTokenRepository", lambda db: NoTokenRepo())
    svc = AuthService(db=None)

    async def run_no():
        ok = await svc.revoke_refresh_token("nope")
        assert ok is False

    import asyncio

    asyncio.run(run_no())

    token_repo = TokenRepo()
    monkeypatch.setattr("app.services.auth_service.RefreshTokenRepository", lambda db: token_repo)
    svc = AuthService(db=None)

    async def run_yes():
        ok = await svc.revoke_refresh_token("exists")
        assert ok is True

    asyncio.run(run_yes())


def test_update_user(monkeypatch):
    class RepoUpdate(DummyRepo):
        async def update(self, user_id, data):
            if user_id == "exists":
                return type("U", (), {"id": user_id, "email": "ok@e.com", "name": data.get("name")})
            return None

    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: RepoUpdate())

    svc = AuthService(db=None)

    async def run_ok():
        u = await svc.update_user("exists", {"name": "NewName"})
        assert u.name == "NewName"

    import asyncio

    asyncio.run(run_ok())

    async def run_notfound():
        with pytest.raises(HTTPException) as exc:
            await svc.update_user("missing", {})
        assert exc.value.status_code == 404

    asyncio.run(run_notfound())


def test_register_hash_and_email_lowercased(monkeypatch):
    class CaptureRepo(DummyRepo):
        def __init__(self):
            super().__init__(exists=False)
            self.created = None

        async def create(self, user):
            user.id = "u_created"
            self.created = user
            return user

    repo = CaptureRepo()
    monkeypatch.setattr("app.services.auth_service.UserRepository", lambda db: repo)

    svc = AuthService(db=None)

    async def run():
        user, token = await svc.register(type("D", (), {"email": "UPPER@EX.COM", "password": "s3cret", "name": "n", "language_preference": "en"})())
        assert user.email == "upper@ex.com"
        assert hasattr(user, "hashed_password") and user.hashed_password != "s3cret"
        from app.core.security import verify_password
        assert verify_password("s3cret", user.hashed_password)
        assert isinstance(token, str) and len(token) > 10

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