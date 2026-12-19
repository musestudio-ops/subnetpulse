"""Deterministic subnet economics math.

All functions are pure: given the same inputs they return the same outputs,
so projections can be unit-tested and reproduced in CI without network access.

Model notes (Bittensor dynamic TAO era):
- Each subnet receives a share of the block TAO emission proportional to its
  alpha price relative to the sum of alpha prices across subnets.
- 1 block = 12 seconds on Finney, so ~7,200 blocks/day.
- Emission to a subnet splits between miners, validators and the subnet owner
  (default owner cut 18% of subnet emission; the remainder splits by stake /
  incentive within each role).
"""
from __future__ import annotations

BLOCKS_PER_DAY = 7200  # 12s block time
DEFAULT_OWNER_CUT = 0.18


def emission_share(alpha_price: float, all_alpha_prices: list[float]) -> float:
    """Share of total TAO emission for one subnet (price-weighted)."""
    if alpha_price < 0:
        raise ValueError("alpha_price must be >= 0")
    total = sum(p for p in all_alpha_prices if p > 0)
    if total <= 0:
        return 0.0
    return alpha_price / total


def daily_tao_emission(total_daily_tao: float, share: float) -> float:
    if total_daily_tao < 0 or not 0.0 <= share <= 1.0:
        raise ValueError("invalid emission inputs")
    return total_daily_tao * share


def split_emission(daily_tao: float, owner_cut: float = DEFAULT_OWNER_CUT) -> dict:
    """Split subnet emission into owner / validator / miner pools (TAO/day)."""
    if daily_tao < 0 or not 0.0 <= owner_cut <= 1.0:
        raise ValueError("invalid split inputs")
    owner = daily_tao * owner_cut
    rest = daily_tao - owner
    return {"owner": owner, "validators": rest / 2, "miners": rest / 2}


def participant_daily_tao(pool_tao: float, weight: float, total_weight: float) -> float:
    """TAO/day for one participant given their weight within a role pool."""
    if pool_tao < 0 or weight < 0 or total_weight <= 0:
        raise ValueError("invalid participant inputs")
    return pool_tao * (weight / total_weight)


def projected_apy(stake_tao: float, daily_tao: float) -> float:
    """Simple (non-compounded) APY % for a stake earning daily_tao."""
    if stake_tao <= 0:
        raise ValueError("stake must be > 0")
    return (daily_tao * 365 / stake_tao) * 100


def breakeven_alpha_price(
    target_daily_tao: float, total_daily_tao: float, other_alpha_sum: float
) -> float:
    """Alpha price at which a subnet earns target_daily_tao.

    Solves target = total * p / (p + others)  ->  p = target*others/(total-target).
    """
    if target_daily_tao < 0 or total_daily_tao <= 0 or other_alpha_sum < 0:
        raise ValueError("invalid breakeven inputs")
    if target_daily_tao >= total_daily_tao:
        raise ValueError("target must be below total daily emission")
    if target_daily_tao == 0:
        return 0.0
    return target_daily_tao * other_alpha_sum / (total_daily_tao - target_daily_tao)
