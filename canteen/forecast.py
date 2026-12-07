


from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Any

import numpy as np


def _build_daily_matrix(
    orders: list[dict[str, Any]],
) -> tuple[list[date], list[str], dict[str, dict[date, int]]]:
    """Aggregate quantities into a complete calendar grid, including zero-sale days."""
    if not orders:
        return [], [], {}

    raw_counts: dict[str, dict[date, int]] = defaultdict(
        lambda: defaultdict(int)
    )
    all_dates: list[date] = []
    items_set: set[str] = set()

    for order in orders:
        # Read date from ts, date, or timestamp.
        ts = order.get("ts")

        if isinstance(ts, datetime):
            current_date = ts.date()
        elif isinstance(ts, date):
            current_date = ts
        else:
            date_value = (
                order.get("date")
                or order.get("timestamp")
                or ts
                or ""
            )

            if isinstance(date_value, datetime):
                current_date = date_value.date()
            elif isinstance(date_value, date):
                current_date = date_value
            else:
                date_str = str(date_value).strip()

                if not date_str:
                    continue

                try:
                    current_date = datetime.fromisoformat(
                        date_str.replace("Z", "+00:00")
                    ).date()
                except ValueError:
                    current_date = datetime.strptime(
                        date_str[:10], "%Y-%m-%d"
                    ).date()

        item = str(order.get("item") or "").strip()
        if not item:
            continue

        quantity = int(order.get("qty", order.get("quantity", 1)))

        all_dates.append(current_date)
        items_set.add(item)
        raw_counts[item][current_date] += quantity

    if not all_dates:
        return [], [], {}

    items = sorted(items_set)

    start_date = min(all_dates)
    end_date = max(all_dates)

    num_days = (end_date - start_date).days + 1

    calendar_days = [
        start_date + timedelta(days=i)
        for i in range(num_days)
    ]

    grid: dict[str, dict[date, int]] = {
        item: {
            current_date: raw_counts[item][current_date]
            for current_date in calendar_days
        }
        for item in items
    }

    return calendar_days, items, grid


def forecast_naive_last_week(
    orders: list[dict[str, Any]], days: int = 7
) -> dict[str, dict[str, int]]:
    """Baseline: repeat the corresponding weekday from the previous week."""
    calendar_days, items, grid = _build_daily_matrix(orders)

    if not calendar_days:
        return {}

    last_day = calendar_days[-1]
    result: dict[str, dict[str, int]] = {}

    for step in range(1, days + 1):
        target_day = last_day + timedelta(days=step)
        ref_day = target_day - timedelta(days=7)

        day_key = target_day.isoformat()
        result[day_key] = {}

        for item in items:
            val = grid[item].get(ref_day, 0)
            result[day_key][item] = max(0, int(round(val)))

    return result


def forecast_weekday_ewma(
    orders: list[dict[str, Any]], days: int = 7, decay: float = 0.75
) -> dict[str, dict[str, int]]:
    """Method A: Exponentially weighted average of matching weekdays."""
    calendar_days, items, grid = _build_daily_matrix(orders)

    if not calendar_days:
        return {}

    last_day = calendar_days[-1]
    result: dict[str, dict[str, int]] = {}

    for step in range(1, days + 1):
        target_day = last_day + timedelta(days=step)
        weekday = target_day.weekday()

        day_key = target_day.isoformat()
        result[day_key] = {}

        for item in items:
            matching = [
                grid[item][d]
                for d in calendar_days
                if d.weekday() == weekday
            ]

            if not matching:
                prediction = 0.0
            else:
                weights = [
                    decay ** (len(matching) - 1 - i)
                    for i in range(len(matching))
                ]

                prediction = sum(
                    value * weight
                    for value, weight in zip(matching, weights)
                ) / sum(weights)

            result[day_key][item] = max(
                0, int(round(prediction))
            )

    return result


def forecast_trend_weekday(
    orders: list[dict[str, Any]], days: int = 7
) -> dict[str, dict[str, int]]:
    """Method B: Linear time trend with weekday seasonal ratio."""
    calendar_days, items, grid = _build_daily_matrix(orders)

    if not calendar_days:
        return {}

    n = len(calendar_days)
    last_day = calendar_days[-1]

    x = np.arange(n, dtype=float)

    result: dict[str, dict[str, int]] = {
        (last_day + timedelta(days=step)).isoformat(): {}
        for step in range(1, days + 1)
    }

    for item in items:
        y = np.array(
            [grid[item][d] for d in calendar_days],
            dtype=float,
        )

        overall_mean = float(np.mean(y))

        if overall_mean == 0:
            for step in range(1, days + 1):
                target_day = last_day + timedelta(days=step)
                result[target_day.isoformat()][item] = 0
            continue

        # Calculate weekday factors.
        weekday_factors: dict[int, float] = {}

        for weekday in range(7):
            weekday_values = [
                grid[item][d]
                for d in calendar_days
                if d.weekday() == weekday
            ]

            weekday_factors[weekday] = (
                float(np.mean(weekday_values)) / overall_mean
                if weekday_values
                else 1.0
            )

        # Remove weekday seasonality before fitting the trend.
        deseasonalized = np.array(
            [
                grid[item][d] / weekday_factors[d.weekday()]
                if weekday_factors[d.weekday()] > 0
                else grid[item][d]
                for d in calendar_days
            ],
            dtype=float,
        )

        if n >= 14:
            slope, intercept = np.polyfit(
                x, deseasonalized, 1
            )

            slope = float(
                np.clip(
                    slope,
                    -overall_mean * 0.03,
                    overall_mean * 0.03,
                )
            )
        else:
            slope = 0.0
            intercept = overall_mean

        for step in range(1, days + 1):
            target_day = last_day + timedelta(days=step)
            future_idx = n - 1 + step

            trend_level = max(
                0.0,
                intercept + slope * future_idx,
            )

            prediction = (
                trend_level * weekday_factors[target_day.weekday()]
            )

            result[target_day.isoformat()][item] = max(
                0, int(round(prediction))
            )

    return result


def forecast(
    orders: list[dict[str, Any]], days: int = 7
) -> dict[str, dict[str, int]]:
    """Predict item quantities for the next requested number of days."""
    return forecast_trend_weekday(orders, days=days)


def cooking_plan(
    forecast_data: dict[str, dict[str, int]]
) -> list[str]:
    """Generate one cooking instruction per item."""
    if not forecast_data:
        return []

    sorted_days = sorted(forecast_data.keys())
    num_days = len(sorted_days)

    items = sorted({
        item
        for day_map in forecast_data.values()
        for item in day_map
    })

    lines: list[str] = []

    for item in items:
        total_qty = sum(
            forecast_data[d].get(item, 0)
            for d in sorted_days
        )

        peak_day = max(
            sorted_days,
            key=lambda d: forecast_data[d].get(item, 0),
        )

        peak_qty = forecast_data[peak_day].get(item, 0)

        weekday_abbr = datetime.strptime(
            peak_day, "%Y-%m-%d"
        ).strftime("%a")

        lines.append(
            f"{item}: cook {total_qty} over the next {num_days} days, "
            f"most on {weekday_abbr} {peak_day} ({peak_qty})"
        )

    return lines
