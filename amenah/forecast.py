"""Leakage-free rolling-origin, one-step demand baseline evaluation."""
from math import isfinite
from statistics import mean


def predict(history, model, *, window=3, season=12, alpha=0.3):
    if not history or any(not isfinite(x) or x < 0 for x in history):
        raise ValueError("History must be nonempty, finite and nonnegative")
    if model == "naive":
        return history[-1]
    if model == "moving_average":
        if window < 1:
            raise ValueError("Window must be positive")
        return mean(history[-window:])
    if model == "seasonal_naive":
        if season < 1 or len(history) < season:
            raise ValueError("Insufficient seasonal history")
        return history[-season]
    if model == "exponential_smoothing":
        if not 0 < alpha <= 1:
            raise ValueError("Alpha must be in (0, 1]")
        level = history[0]
        for value in history[1:]:
            level = alpha * value + (1 - alpha) * level
        return level
    raise ValueError(f"Unknown model: {model}")


def rolling_backtest(series, model, *, min_train=12, **kwargs):
    if min_train < 1 or min_train >= len(series):
        raise ValueError("Need both a training period and holdout observations")
    if any(not isfinite(x) or x < 0 for x in series):
        raise ValueError("Series must be finite and nonnegative")
    actual = list(series[min_train:])
    predicted = [predict(series[:i], model, **kwargs) for i in range(min_train, len(series))]
    absolute = [abs(a - p) for a, p in zip(actual, predicted)]
    total = sum(actual)
    return {
        "model": model, "n": len(actual), "mae": mean(absolute),
        "wape": sum(absolute) / total if total else None,
        "actual": actual, "predicted": predicted,
    }
