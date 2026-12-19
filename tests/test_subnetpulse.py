import pytest

from subnetpulse.economics import (
    breakeven_alpha_price,
    daily_tao_emission,
    emission_share,
    participant_daily_tao,
    projected_apy,
    split_emission,
)
from subnetpulse.risk import price_percentile, risk_score


def test_emission_share_price_weighted():
    assert emission_share(2.0, [1.0, 2.0, 1.0]) == pytest.approx(0.5)
    assert emission_share(0.0, [1.0, 2.0]) == 0.0
    assert emission_share(1.0, []) == 0.0


def test_daily_and_split():
    assert daily_tao_emission(3600, 0.5) == 1800
    s = split_emission(100)
    assert s["owner"] == pytest.approx(18)
    assert s["validators"] == pytest.approx(41)
    assert s["miners"] == pytest.approx(41)


def test_participant_and_apy():
    assert participant_daily_tao(41, 1, 4) == pytest.approx(10.25)
    assert projected_apy(100, 1) == pytest.approx(365.0)


def test_breakeven_inverts_share():
    p = breakeven_alpha_price(360, 3600, 9.0)
    assert p == pytest.approx(1.0)
    assert emission_share(p, [p, 9.0]) == pytest.approx(0.1)
    with pytest.raises(ValueError):
        breakeven_alpha_price(3600, 3600, 9.0)


def test_risk_bands():
    prices = [0.1, 0.5, 1.0, 2.0, 5.0]
    assert price_percentile(5.0, prices) == pytest.approx(80)
    low = risk_score(5.0, prices, tao_liquidity=5000)
    assert low["band"] == "low"
    high = risk_score(0.1, prices, tao_liquidity=10)
    assert high["band"] == "critical"
    assert high["score"] > low["score"]


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        emission_share(-1, [1.0])
    with pytest.raises(ValueError):
        split_emission(100, owner_cut=2)
    with pytest.raises(ValueError):
        projected_apy(0, 1)
