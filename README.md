# SubnetPulse

Offline, deterministic tooling for Bittensor subnet builders: project TAO
emission from alpha prices, split it across owner/validator/miner pools,
compute participant APY and breakeven alpha prices, and score
deregistration risk from price percentile + liquidity depth.

Built for the **2026 Bittensor Global Hackathon** (Developer Tools and
Infrastructure track). No network, API keys, or wallet required — every
calculation is a pure function with unit tests, so projections reproduce
exactly in CI.

## Install

```bash
pip install -e .
```

## Usage

```bash
# Project emission for a subnet priced at 0.42 alpha among peers
subnetpulse calc --alpha-price 0.42 --all-prices 0.42,1.10,0.85,2.30 \
  --stake 100 --weight 3 --total-weight 120

# Deregistration-risk score
subnetpulse risk --alpha-price 0.42 --all-prices 0.42,1.10,0.85,2.30 \
  --tao-liquidity 850

# Alpha price needed to earn 25 TAO/day
subnetpulse breakeven --target-daily-tao 25 --other-alpha-sum 4.25
```

## Model

- Emission share is price-weighted: `share = alpha_price / sum(alpha_prices)`.
- Owner cut defaults to 18%; the remainder splits evenly between validator
  and miner pools; participants earn pro-rata by weight within their pool.
- Risk score = 0.6 × (100 − price percentile) + 0.4 × liquidity shortfall
  vs a 1,000 TAO reference floor. Bands: low / moderate / elevated / critical.

## Tests

```bash
python -m pytest tests/ -q
```

## Roadmap

- Optional live mode: pull alpha prices + liquidity from public subtensor
  RPC / Taostats and feed the same pure functions.
- Historical backtest: replay daily price snapshots to validate projections.

AI-assisted build by Muse Studio (disclosed). MIT licensed.
