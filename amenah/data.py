"""Streaming CSV ingestion for monthly, aggregate demand proxies."""
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
import csv
import re


def month_key(value):
    value = str(value).strip()
    if re.fullmatch(r"\d{6}", value):
        value = value[:4] + "-" + value[4:]
    if not re.fullmatch(r"\d{4}-\d{2}", value):
        raise ValueError(f"Invalid month: {value!r}")
    date.fromisoformat(value + "-01")
    return value


def load_monthly(path, *, month_col="month", product_col="product", quantity_col="quantity"):
    """Aggregate rows by product and month; reject invalid or negative quantities.

    The caller must choose a consistent quantity unit and source scope.
    Missing months are not silently treated as zero.
    """
    totals = defaultdict(Decimal)
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {month_col, product_col, quantity_col}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Missing columns: {sorted(required - set(reader.fieldnames or []))}")
        for number, row in enumerate(reader, 2):
            try:
                month = month_key(row[month_col])
                product = row[product_col].strip()
                q = Decimal(row[quantity_col])
                if not product or not q.is_finite() or q < 0:
                    raise ValueError("Product must be nonempty and quantity finite/nonnegative")
            except (ValueError, TypeError, AttributeError, InvalidOperation) as exc:
                raise ValueError(f"Invalid row {number}: {exc}") from exc
            totals[(product, month)] += q
    if not totals:
        raise ValueError("No data rows found")
    return [(product, month, quantity) for (product, month), quantity in sorted(totals.items())]


def series_for(rows, product):
    selected = [(m, float(q)) for p, m, q in rows if p == product]
    if not selected:
        raise ValueError("Unknown product")
    selected.sort()
    for (a, _), (b, _) in zip(selected, selected[1:]):
        ay, am = map(int, a.split("-"))
        by, bm = map(int, b.split("-"))
        if by * 12 + bm != ay * 12 + am + 1:
            raise ValueError(f"Missing or duplicate month between {a} and {b}")
    return [q for _, q in selected]


def write_monthly(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["product", "month", "quantity"])
        writer.writerows(rows)
