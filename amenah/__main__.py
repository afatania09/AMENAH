"""CLI for the reproducible offline research prototype."""
import argparse
import json
from random import Random
from .data import load_monthly, write_monthly, series_for
from .forecast import rolling_backtest
from .inventory import Policy, compare_policies


def demo(seed=42, runs=100):
    rng = Random(seed)
    monthly = [max(0, round(220 + 35 * (i % 12 in (0, 1, 11)) + rng.gauss(0, 12))) for i in range(36)]
    models = ("naive", "moving_average", "seasonal_naive", "exponential_smoothing")
    forecast = [rolling_backtest(monthly, model, min_train=24) for model in models]
    policies = {"fixed": Policy(16, 48, 4), "higher_buffer": Policy(32, 64, 4),
                "large_buffer": Policy(48, 80, 4)}
    return {"data_origin": "synthetic only", "seed": seed, "runs": runs,
            "forecast_unit": "synthetic monthly quantity",
            "inventory_unit": "independent synthetic daily units",
            "forecast_backtest": forecast, "inventory_comparison": compare_policies(policies, runs=runs, seed=seed)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("demo")
    d.add_argument("--seed", type=int, default=42)
    d.add_argument("--runs", type=int, default=100)
    d.add_argument("--output")
    i = sub.add_parser("ingest")
    i.add_argument("input")
    i.add_argument("output")
    for col in ("month", "product", "quantity"):
        i.add_argument(f"--{col}-col", default=col)
    b = sub.add_parser("backtest")
    b.add_argument("input")
    b.add_argument("product")
    b.add_argument("--min-train", type=int, default=12)
    args = parser.parse_args()
    if args.command == "ingest":
        rows = load_monthly(args.input, month_col=args.month_col, product_col=args.product_col, quantity_col=args.quantity_col)
        write_monthly(args.output, rows)
        return
    if args.command == "backtest":
        series = series_for(load_monthly(args.input), args.product)
        result = [rolling_backtest(series, m, min_train=args.min_train) for m in
                  ("naive", "moving_average", "seasonal_naive", "exponential_smoothing")]
    else:
        result = demo(args.seed, args.runs)
    payload = json.dumps(result, indent=2, allow_nan=False)
    if getattr(args, "output", None):
        with open(args.output, "w", encoding="utf-8") as stream:
            stream.write(payload + "\n")
    else:
        print(payload)


if __name__ == "__main__":
    main()
