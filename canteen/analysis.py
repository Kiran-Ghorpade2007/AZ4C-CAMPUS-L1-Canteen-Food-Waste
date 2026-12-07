
"""Part A: clean the canteen's orders and answer the manager's questions.

Write each function so it does exactly what its docstring says. `load_menu` is done for you.
"""
from __future__ import annotations

import csv
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict

PAYMENTS = ("cash", "upi", "card")


def load_menu(path: str | Path) -> dict[str, dict]:
    """The menu as {item: {"category": str, "price": float}}. Done for you."""
    with open(path, newline="", encoding="utf-8") as f:
        return {
            r["item"]: {
                "category": r["category"],
                "price": float(r["price"])
            }
            for r in csv.DictReader(f)
        }


def load_orders(path: str | Path) -> list[dict]:
    """Read every raw CSV row as a dictionary of strings."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clean(rows: list[dict], menu: dict[str, dict]) -> list[dict]:
    """Clean the raw orders and return trusted orders."""
    cleaned = []
    seen_ids = set()

    # Create a lookup for menu names ignoring spaces and capitals
    menu_lookup = {
        " ".join(name.split()).casefold(): name
        for name in menu
    }

    for row in rows:
        order_id = row.get("order_id", "").strip()

        # Remove missing or duplicate order IDs
        if not order_id or order_id in seen_ids:
            continue

        # Read timestamp in either supported format
        raw_ts = row.get("timestamp", "").strip()
        ts = None

        for date_format in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M"):
            try:
                ts = datetime.strptime(raw_ts, date_format)
                break
            except ValueError:
                pass

        if ts is None:
            continue

        # Check quantity
        try:
            qty = int(row.get("qty", "").strip())
            if qty <= 0:
                continue
        except (ValueError, AttributeError):
            continue

        # Clean item name and match it with menu
        raw_item = " ".join(row.get("item", "").split()).casefold()
        item = menu_lookup.get(raw_item)

        if item is None:
            continue

        # Clean payment method
        payment = row.get("payment", "").strip().lower()

        if payment not in PAYMENTS:
            continue

        # Get price from menu, not from raw CSV
        price = float(menu[item]["price"])

        cleaned.append({
            "order_id": order_id,
            "ts": ts,
            "student_id": row.get("student_id", "").strip(),
            "item": item,
            "qty": qty,
            "payment": payment,
            "price": price
        })

        # Mark ID as seen only after a valid row is accepted
        seen_ids.add(order_id)

    return cleaned


def total_revenue(orders: list[dict]) -> float:
    """Calculate total revenue rounded to two decimal places."""
    total = sum(order["qty"] * order["price"] for order in orders)
    return round(total, 2)


def top_items(orders: list[dict], n: int = 3) -> list[tuple[str, int]]:
    """Find the n most sold items, with alphabetical tie-breaking."""
    quantities = Counter()

    for order in orders:
        quantities[order["item"]] += order["qty"]

    return sorted(
        quantities.items(),
        key=lambda x: (-x[1], x[0])
    )[:max(0, n)]


def busiest_hour(orders: list[dict]) -> int:
    """Find the hour with the most orders. Earlier hour wins a tie."""
    if not orders:
        return 0

    hour_counts = Counter()

    for order in orders:
        hour_counts[order["ts"].hour] += 1

    return min(
        range(24),
        key=lambda hour: (-hour_counts[hour], hour)
    )


def revenue_by_day(orders: list[dict]) -> dict[str, float]:
    """Calculate revenue for each day in date order."""
    daily_revenue = defaultdict(float)

    for order in orders:
        day = order["ts"].strftime("%Y-%m-%d")
        daily_revenue[day] += order["qty"] * order["price"]

    return {
        day: round(daily_revenue[day], 2)
        for day in sorted(daily_revenue)
    }
