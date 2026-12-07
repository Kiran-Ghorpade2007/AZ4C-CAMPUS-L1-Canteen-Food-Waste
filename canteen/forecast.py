"""Part D: forecast how much of each item the canteen will sell, and turn it into a cooking plan.

Write `forecast` and `cooking_plan` so they do exactly what their docstrings say. `mae` is done for you: use it in
RESEARCH.md to compare your methods on a held-back last week of your own data.
You may use the standard library, numpy or pandas (add what you use to requirements.txt).
"""
# from __future__ import annotations


# def forecast(orders: list[dict], days: int = 7) -> dict[str, dict[str, int]]:
#     """Predict how many of each item will be sold on each of the `days` days after the last order date.

#     `orders` are clean orders (what Part A's clean() returns). Return
#     {"YYYY-MM-DD": {item: quantity, ...}, ...} with:

#     - exactly `days` dates: the day after the last order date, the day after that, and so on, in date order;
#     - every item that appears in `orders`, on every date;
#     - each quantity a whole number (int), 0 or more.

#     A day between the first and last order date with no orders counts as 0 sold.
#     """
#     raise NotImplementedError


from datetime import timedelta
from collections import defaultdict


def forecast(orders: list[dict], days: int = 7) -> dict[str, dict[str, int]]:
    """Predict sales for the next `days` days using historical weekday averages."""

    if not orders or days <= 0:
        return {}

    # Find all items and the first and last order dates
    items = sorted({order["item"] for order in orders})

    first_date = min(order["ts"].date() for order in orders)
    last_date = max(order["ts"].date() for order in orders)

    # Store daily sales for each item
    daily_sales = defaultdict(lambda: defaultdict(int))

    for order in orders:
        day = order["ts"].date()
        item = order["item"]
        daily_sales[day][item] += order["qty"]

    # Include days with no orders as zero
    history = {}
    current_date = first_date

    while current_date <= last_date:
        history[current_date] = {
            item: daily_sales[current_date][item]
            for item in items
        }
        current_date += timedelta(days=1)

    # Calculate predictions
    result = {}

    for offset in range(1, days + 1):
        future_date = last_date + timedelta(days=offset)

        predictions = {}

        for item in items:
            # Find previous days having the same weekday
            matching_days = [
                sales[item]
                for date, sales in history.items()
                if date.weekday() == future_date.weekday()
            ]

            # Use the average of the last four matching weekdays
            if matching_days:
                matching_days = matching_days[-4:]
                average = sum(matching_days) / len(matching_days)
            else:
                average = sum(
                    sales[item] for sales in history.values()
                ) / len(history)

            predictions[item] = max(0, int(round(average)))

        result[future_date.strftime("%Y-%m-%d")] = predictions

    return result


# def cooking_plan(fc: dict[str, dict[str, int]]) -> list[str]:
#     """One line per item for the cook, items in alphabetical order.

#     `fc` is what forecast() returns. Each line starts with "<item>: cook <total> over the next <n> days", where
#     <total> is the sum of that item's forecast and <n> is the number of dates in `fc`. After that, add anything that
#     helps the cook, for example the busiest day:
#     "Samosa: cook 84 over the next 7 days, most on Wed 2026-09-16 (16)"
#     """
#     raise NotImplementedError


# def mae(fc: dict[str, dict[str, int]], actual: dict[str, dict[str, int]]) -> float:
#     """Mean absolute error: the average of |forecast - actual| over every (date, item) in `actual`. Done for you.

#     A date or item missing from `fc` counts as a forecast of 0. Lower is better.
#     """
#     errors = [abs(fc.get(d, {}).get(i, 0) - q) for d in actual for i, q in actual[d].items()]
#     return sum(errors) / len(errors)

def cooking_plan(fc: dict[str, dict[str, int]]) -> list[str]:
    """Create cooking instructions for each item in alphabetical order."""

    if not fc:
        return []

    items = sorted({
        item
        for daily_items in fc.values()
        for item in daily_items
    })

    total_days = len(fc)
    lines = []

    for item in items:

        # Calculate total quantity for the item
        total = sum(
            daily_items.get(item, 0)
            for daily_items in fc.values()
        )

        # Find the day with the highest predicted sales
        busiest_day = max(
            fc,
            key=lambda date: (
                fc[date].get(item, 0),
                # Earlier date wins a tie
                -list(fc).index(date)
            )
        )

        quantity = fc[busiest_day].get(item, 0)

        # Format the date
        from datetime import datetime
        formatted_date = datetime.strptime(
            busiest_day, "%Y-%m-%d"
        ).strftime("%a %Y-%m-%d")

        lines.append(
            f"{item}: cook {total} over the next {total_days} days, "
            f"most on {formatted_date} ({quantity})"
        )

    return lines
def mae(fc: dict[str, dict[str, int]],
        actual: dict[str, dict[str, int]]) -> float:

    errors = [
        abs(fc.get(date, {}).get(item, 0) - quantity)
        for date in actual
        for item, quantity in actual[date].items()
    ]

    return sum(errors) / len(errors) if errors else 0.0