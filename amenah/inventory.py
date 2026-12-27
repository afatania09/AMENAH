"""Single-product, discrete-period lost-sales inventory experiment."""
from dataclasses import dataclass
from math import ceil, isfinite
from statistics import mean
from random import Random


@dataclass(frozen=True)
class Policy:
    reorder_point: int
    order_up_to: int
    pack_size: int = 1

    def __post_init__(self):
        if any(type(x) is not int for x in (self.reorder_point, self.order_up_to, self.pack_size)):
            raise ValueError("Policy quantities must be integers")
        if not 0 <= self.reorder_point < self.order_up_to or self.pack_size < 1:
            raise ValueError("Require 0 <= reorder point < target and positive pack size")

    def order(self, position):
        if position > self.reorder_point:
            return 0
        return ceil(max(0, self.order_up_to - position) / self.pack_size) * self.pack_size


@dataclass(frozen=True)
class Costs:
    holding: float = 0.1
    shortage: float = 5.0
    order: float = 2.0
    purchase: float = 1.0

    def __post_init__(self):
        if any(not isfinite(v) or v < 0 for v in (self.holding, self.shortage, self.order, self.purchase)):
            raise ValueError("Costs must be finite and nonnegative")


def simulate(demand, lead_times, policy, *, initial_stock=0, costs=Costs()):
    """Receive, fulfil, then order. Lead times are positive whole periods.

    Unmet demand is lost, not backlogged. Orders due beyond the horizon
    remain outstanding; purchase cost is charged when orders are placed.
    """
    if not demand or len(demand) != len(lead_times):
        raise ValueError("Demand and lead times must be nonempty and aligned")
    if type(initial_stock) is not int or initial_stock < 0:
        raise ValueError("Initial stock must be a nonnegative integer")
    if any(type(x) is not int or x < 0 for x in demand):
        raise ValueError("Demand must be nonnegative integers")
    if any(type(x) is not int or x < 1 for x in lead_times):
        raise ValueError("Lead times must be positive integers")
    stock = initial_stock
    pending = {}
    rows = []
    for t, requested in enumerate(demand):
        opening = stock
        received = pending.pop(t, 0)
        stock += received
        fulfilled = min(stock, requested)
        stock -= fulfilled
        unmet = requested - fulfilled
        quantity = policy.order(stock + sum(pending.values()))
        if quantity:
            due = t + lead_times[t]
            pending[due] = pending.get(due, 0) + quantity
        cost = costs.holding * stock + costs.shortage * unmet + costs.order * bool(quantity) + costs.purchase * quantity
        assert opening + received == fulfilled + stock
        rows.append(dict(period=t, opening=opening, received=received, demand=requested,
                         fulfilled=fulfilled, unmet=unmet, closing=stock, ordered=quantity, cost=cost))
    total = sum(demand)
    return {"fill_rate": sum(r["fulfilled"] for r in rows) / total if total else None,
            "stockout_frequency": mean(r["unmet"] > 0 for r in rows),
            "mean_inventory": mean(r["closing"] for r in rows),
            "total_cost": sum(r["cost"] for r in rows),
            "outstanding": sum(pending.values()), "rows": rows}


def compare_policies(policies, *, runs=100, periods=90, seed=42, initial_stock=30,
                     daily_mean=8, daily_sd=3, min_lead=1, max_lead=5):
    """Paired synthetic scenarios; each policy sees the same exogenous draws."""
    if not policies or runs < 1 or periods < 1 or min_lead < 1 or max_lead < min_lead:
        raise ValueError("Invalid experiment settings")
    if daily_mean < 0 or daily_sd < 0 or not all(isfinite(x) for x in (daily_mean, daily_sd)):
        raise ValueError("Invalid synthetic demand parameters")
    rng = Random(seed)
    results = {name: [] for name in policies}
    for _ in range(runs):
        demand = [max(0, round(rng.gauss(daily_mean, daily_sd))) for _ in range(periods)]
        lead = [rng.randint(min_lead, max_lead) for _ in range(periods)]
        for name, policy in policies.items():
            results[name].append(simulate(demand, lead, policy, initial_stock=initial_stock))
    keys = ("fill_rate", "stockout_frequency", "mean_inventory", "total_cost")
    summary = {}
    for name, observations in results.items():
        summary[name] = {}
        for key in keys:
            values = sorted(r[key] for r in observations if r[key] is not None)
            summary[name][key] = ({"mean": mean(values),
                "p05": values[int(0.05 * (len(values) - 1))],
                "p95": values[int(0.95 * (len(values) - 1))]}
                if values else None)
    return summary
