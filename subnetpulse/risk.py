"""Deregistration-risk scoring for subnets.

Subnets with the lowest alpha prices face deregistration when a new subnet
registers. The score below is a transparent heuristic (not an official
metric): it ranks a subnet by price percentile, liquidity depth and
emission share so builders can see how close to the edge a subnet sits.
"""
from __future__ import annotations


def price_percentile(alpha_price: float, all_alpha_prices: list[float]) -> float:
    """Percentile (0-100) of alpha_price among all subnet alpha prices."""
    prices = sorted(p for p in all_alpha_prices if p > 0)
    if not prices:
        return 0.0
    below = sum(1 for p in prices if p < alpha_price)
    return 100 * below / len(prices)


def risk_score(
    alpha_price: float,
    all_alpha_prices: list[float],
    tao_liquidity: float,
    min_liquidity_reference: float = 1000.0,
) -> dict:
    """Return {score 0-100 (higher = riskier), band, factors}.

    Factors: price percentile (weight 0.6) and liquidity depth vs a
    reference floor (weight 0.4).
    """
    if alpha_price < 0 or tao_liquidity < 0 or min_liquidity_reference <= 0:
        raise ValueError("invalid risk inputs")
    pct = price_percentile(alpha_price, all_alpha_prices)
    price_risk = 100 - pct
    liquidity_ratio = min(tao_liquidity / min_liquidity_reference, 1.0)
    liquidity_risk = 100 * (1 - liquidity_ratio)
    score = 0.6 * price_risk + 0.4 * liquidity_risk
    band = "critical" if score >= 75 else "elevated" if score >= 50 else "moderate" if score >= 25 else "low"
    return {
        "score": round(score, 2),
        "band": band,
        "price_percentile": round(pct, 2),
        "liquidity_ratio": round(liquidity_ratio, 4),
    }
