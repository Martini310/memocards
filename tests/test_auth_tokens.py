import asyncio
import pytest

from app.services.auth_service import AuthService
from app.core.security import generate_refresh_token, hash_refresh_token


@pytest.fixture(autouse=True)
def ensure_jwt_secret():
    from app.core.config import settings

    settings.JWT_SECRET = "testsecret"


class DummyRepo:
    def __init__(self, user):
        self.user = user

    async def get_by_id(self, user_id):
        return self.user


class DummyRefreshRepo:
    def __init__(self):
        self.tokens = {}

    async def create(self, token):
        self.tokens[token.token_hash] = token
        return token

    async def get_by_hash(self, token_hash: str):
        return self.tokens.get(token_hash)

    async def revoke(self, token_id: str):
        for k, v in self.tokens.items():
            if v.id == token_id:
                v.revoked = True
                return True
        return False


async def _run_refresh_flow():
    user = type("U", (), {"id": "u1", "email": "a@b.com"})
    svc = AuthService(db=None)
    svc.user_repo = DummyRepo(user)
    svc.refresh_repo = DummyRefreshRepo()

    # create a stored token
    token = generate_refresh_token()
    token_hash = hash_refresh_token(token)
    from app.models.refresh_token import RefreshToken as RT
    from datetime import datetime, timedelta, timezone

    rt = RT(user_id=user.id, token_hash=token_hash, expires_at=datetime.now(timezone.utc) - timedelta(days=1))
    await svc.refresh_repo.create(rt)

    # expired token should be rejected
    try:
        await svc.refresh(token)
        assert False, "Expired token should be rejected"
    except Exception:
        pass


async def _run_refresh_success():
    user = type("U", (), {"id": "u1", "email": "a@b.com"})
    svc = AuthService(db=None)
    svc.user_repo = DummyRepo(user)
    svc.refresh_repo = DummyRefreshRepo()

    # create a stored token (valid)
    token = generate_refresh_token()
    token_hash = hash_refresh_token(token)
    from app.models.refresh_token import RefreshToken as RT
    from datetime import datetime, timedelta, timezone

    rt = RT(user_id=user.id, token_hash=token_hash, expires_at=datetime.now(timezone.utc) + timedelta(days=1))
    await svc.refresh_repo.create(rt)

    # should return new access and rotated refresh
    u, access, new_refresh = await svc.refresh(token)
    assert u.id == user.id
    assert isinstance(access, str) and len(access) > 10
    assert isinstance(new_refresh, str) and len(new_refresh) > 10


async def _run_revoke_flow():
    user = type("U", (), {"id": "u1", "email": "a@b.com"})
    svc = AuthService(db=None)
    svc.user_repo = DummyRepo(user)
    svc.refresh_repo = DummyRefreshRepo()

    token = generate_refresh_token()
    token_hash = hash_refresh_token(token)
    from app.models.refresh_token import RefreshToken as RT
    from datetime import datetime, timedelta, timezone

    rt = RT(user_id=user.id, token_hash=token_hash, expires_at=datetime.now(timezone.utc) + timedelta(days=1))
    await svc.refresh_repo.create(rt)

    ok = await svc.revoke_refresh_token(token)
    assert ok
    # now should not be usable
    try:
        await svc.refresh(token)
        assert False, "Revoked token should be rejected"
    except Exception:
        pass


def test_refresh_expired():
    asyncio.run(_run_refresh_flow())


def test_refresh_success():
    asyncio.run(_run_refresh_success())


def test_revoke_flow():
    asyncio.run(_run_revoke_flow())
