from app.services.sm2_service import SM2Service
from app.core.config import settings


def test_sm2_interval_capped(monkeypatch):
    # Set a low max-interval to test the cap behavior
    monkeypatch.setattr(settings, "LEARNING_MAX_INTERVAL_DAYS", 10)

    rep = 2  # starting repetition count to trigger multiplier path
    ef = 2.0
    interval = 6

    # Simulate multiple perfect reviews in a row; interval would grow without cap
    for _ in range(5):
        result = SM2Service.calculate(rep, ef, interval, grade=5)
        interval = result["interval"]
        rep = result["repetition_count"]
        ef = result["ease_factor"]
        assert interval <= settings.LEARNING_MAX_INTERVAL_DAYS

    # Ensure at least one capping occurred (interval equals the cap)
    assert interval == settings.LEARNING_MAX_INTERVAL_DAYS
