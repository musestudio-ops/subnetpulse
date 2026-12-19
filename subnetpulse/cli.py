"""SubnetPulse CLI: calc / risk / compare subcommands (offline, deterministic)."""
from __future__ import annotations

import argparse
import json
import sys

from .economics import (
    breakeven_alpha_price,
    daily_tao_emission,
    emission_share,
    participant_daily_tao,
    projected_apy,
    split_emission,
)
from .risk import risk_score


def _parse_prices(text: str) -> list[float]:
    return [float(x) for x in text.split(",") if x.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="subnetpulse")
    sub = parser.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("calc", help="project subnet + participant emission")
    c.add_argument("--alpha-price", type=float, required=True)
    c.add_argument("--all-prices", required=True, help="comma-separated alpha prices incl. this subnet")
    c.add_argument("--total-daily-tao", type=float, default=3600.0)
    c.add_argument("--stake", type=float, default=None, help="your stake (TAO) for APY")
    c.add_argument("--weight", type=float, default=None, help="your weight in role pool")
    c.add_argument("--total-weight", type=float, default=None)

    r = sub.add_parser("risk", help="deregistration-risk score")
    r.add_argument("--alpha-price", type=float, required=True)
    r.add_argument("--all-prices", required=True)
    r.add_argument("--tao-liquidity", type=float, required=True)

    b = sub.add_parser("breakeven", help="alpha price needed for a target emission")
    b.add_argument("--target-daily-tao", type=float, required=True)
    b.add_argument("--total-daily-tao", type=float, default=3600.0)
    b.add_argument("--other-alpha-sum", type=float, required=True)

    args = parser.parse_args(argv)
    if args.cmd == "calc":
        prices = _parse_prices(args.all_prices)
        share = emission_share(args.alpha_price, prices)
        daily = daily_tao_emission(args.total_daily_tao, share)
        out = {"emission_share": share, "subnet_daily_tao": daily, "split": split_emission(daily)}
        if args.weight is not None and args.total_weight is not None:
            mine = participant_daily_tao(out["split"]["validators"], args.weight, args.total_weight)
            out["participant_daily_tao"] = mine
            if args.stake:
                out["projected_apy_pct"] = projected_apy(args.stake, mine)
        print(json.dumps(out, indent=2))
    elif args.cmd == "risk":
        print(json.dumps(risk_score(args.alpha_price, _parse_prices(args.all_prices), args.tao_liquidity), indent=2))
    elif args.cmd == "breakeven":
        print(json.dumps({"breakeven_alpha_price": breakeven_alpha_price(args.target_daily_tao, args.total_daily_tao, args.other_alpha_sum)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
