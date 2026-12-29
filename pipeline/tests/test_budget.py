from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest

from katha import budget, state
from katha.budget import Refused

DAY = date(2026, 12, 30)
CLIP = "video/kling3_0_turbo/1080p"


def spent():
    return sum(float(r["amount"]) for r in state.rows("SELECT amount FROM spend WHERE status!='refunded'"))


def test_a_five_second_clip_costs_ten_credits():
    budget.reserve("ep001", "s01", CLIP, 5, DAY)
    assert spent() == 10


@pytest.mark.parametrize(("item", "day", "why"), [
    ("video/brand_new_model", DAY, "No price on file"),
    (CLIP, date(2027, 1, 4), "expired"),
])  # fmt: skip
def test_an_unknown_or_old_price_means_no_job(item, day, why):
    with pytest.raises(Refused, match=why):
        budget.reserve("ep001", "s01", item, 5, day)
    assert spent() == 0


def test_a_shot_gets_three_attempts():
    for _ in range(3):
        budget.reserve("ep001", "s01", CLIP, 5, DAY)
    with pytest.raises(Refused, match="already used its 3 attempts"):
        budget.reserve("ep001", "s01", CLIP, 5, DAY)


def test_the_episode_limit_holds():
    for n in range(7):
        budget.reserve("ep001", f"s{n}", "video/seedance_2_6/1080p", 5, DAY)
    with pytest.raises(Refused, match="limit for this episode"):
        budget.reserve("ep001", "s99", "video/seedance_2_6/1080p", 5, DAY)
    assert spent() == 560


def test_the_monthly_limit_counts_every_episode():
    for n in range(25):
        budget.reserve(f"ep{n // 7}", f"s{n}", "video/seedance_2_6/1080p", 5, DAY)
    with pytest.raises(Refused, match="limit for this month"):
        budget.reserve("ep9", "s1", "video/seedance_2_6/1080p", 5, DAY)
    assert budget.reserve("ep9", "s1", "voice/elevenlabs", 10, date(2027, 1, 2))


def test_workers_running_together_cannot_overspend():
    def one(n):
        try:
            budget.reserve("ep001", f"s{n}", "video/seedance_2_6/1080p", 5, DAY)
        except Refused:
            return 0
        return 1

    state.connect().close()
    with ThreadPoolExecutor(12) as pool:
        assert sum(pool.map(one, range(24))) == 7


def test_pause_stops_spending(tmp_path):
    (tmp_path / "PAUSE").touch()
    with pytest.raises(Refused, match="PAUSE"):
        budget.reserve("ep001", "s01", CLIP, 5, DAY)


def test_a_failed_job_still_counts_until_it_is_refunded(monkeypatch):
    monkeypatch.setattr(budget, "date", type("D", (date,), {"today": classmethod(lambda cls: DAY)}))
    with pytest.raises(OSError), budget.paid("ep001", "s01", CLIP, 5):
        raise OSError("connection lost")
    assert spent() == 10
    budget.refund(1, "confirmed by provider")
    assert spent() == 0
