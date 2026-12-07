# import csv
# from collections import Counter, defaultdict
# from datetime import datetime
# from pathlib import Path
# from typing import Any


# DATE_FORMATS = (
#     "%Y-%m-%d %H:%M:%S",
#     "%Y-%m-%d %H:%M",
#     "%Y-%m-%dT%H:%M:%S",
#     "%d/%m/%Y %H:%M:%S",
#     "%d/%m/%Y %H:%M",
#     "%d-%m-%Y %H:%M:%S",
#     "%d-%m-%Y %H:%M",
#     "%m/%d/%Y %H:%M:%S",
#     "%m/%d/%Y %H:%M",
#     "%Y-%m-%d",
#     "%d/%m/%Y",
# )

# PAYMENT_ALIASES = {
#     "upi": "UPI",
#     "gpay": "UPI",
#     "phonepe": "UPI",
#     "paytm": "UPI",
#     "cash": "Cash",
#     "card": "Card",
#     "debit card": "Card",
#     "credit card": "Card",
#     "wallet": "Wallet",
# }


# def load_orders(path: str | Path) -> list[dict[str, str]]:
#     """Read the raw CSV into a list of dicts."""
#     with open(path, mode="r", encoding="utf-8-sig", newline="") as f:
#         return list(csv.DictReader(f))


# def load_menu(path: str | Path) -> dict[str, dict[str, Any]]:
#     """Helper to load menu.csv into a lookup keyed by lowercase item name."""
#     menu: dict[str, dict[str, Any]] = {}
#     with open(path, mode="r", encoding="utf-8-sig", newline="") as f:
#         for row in csv.DictReader(f):
#             raw_name = (row.get("item") or row.get("name") or "").strip()
#             if not raw_name:
#                 continue
#             menu[raw_name.lower()] = {
#                 "item": raw_name,
#                 "category": (row.get("category") or "Uncategorized").strip(),
#                 "price": float(row["price"]),
#             }
#     return menu


# def _parse_datetime(raw: str) -> datetime | None:
#     text = (raw or "").strip()
#     if not text:
#         return None
#     for fmt in DATE_FORMATS:
#         try:
#             return datetime.strptime(text, fmt)
#         except ValueError:
#             continue
#     return None


# def _normalize_menu(menu: Any) -> dict[str, tuple[str, float]]:
#     """Support menu passed either as a list of dicts or a dict mapping name -> price/dict."""
#     lookup: dict[str, tuple[str, float]] = {}
#     if isinstance(menu, dict):
#         for k, v in menu.items():
#             key = k.strip().lower()
#             if isinstance(v, dict):
#                 canonical = (v.get("item") or v.get("name") or k).strip()
#                 lookup[key] = (canonical, float(v["price"]))
#             else:
#                 lookup[key] = (k.strip(), float(v))
#     elif isinstance(menu, list):
#         for row in menu:
#             raw_name = (row.get("item") or row.get("name") or "").strip()
#             if raw_name and "price" in row:
#                 lookup[raw_name.lower()] = (raw_name, float(row["price"]))
#     return lookup


# # def clean(rows: list[dict[str, Any]], menu: Any) -> list[dict[str, Any]]:
# #     """
# #     Remove duplicates and broken rows, read both date formats,
# #     tidy item and payment names, and take the price from the menu.
# #     """
# #     menu_lookup = _normalize_menu(menu)
# #     seen: set[tuple[Any, ...]] = set()
# #     cleaned: list[dict[str, Any]] = []

# #     for row in rows:
# #         if not row:
# #             continue

# #         # 1. Parse timestamp
# #         raw_dt = row.get("timestamp") or row.get("datetime") or row.get("date") or ""
# #         dt = _parse_datetime(str(raw_dt))
# #         if dt is None:
# #             continue



# def clean(rows: list[dict[str, Any]], menu: Any) -> list[dict[str, Any]]:
#     """
#     Remove duplicates and broken rows, read both date formats,
#     tidy item and payment names, and take the price from the menu.
#     """
#     menu_lookup = _normalize_menu(menu)
#     seen: set[tuple[Any, ...]] = set()
#     cleaned: list[dict[str, Any]] = []

#     for row in rows:
#         if not row:
#             continue

#         # Parse timestamp
#         raw_dt = (
#             row.get("timestamp")
#             or row.get("datetime")
#             or row.get("date")
#             or ""
#         )

#         dt = _parse_datetime(str(raw_dt))

#         if dt is None:
#             continue

#         # Normalize item name
#         raw_item = str(row.get("item", "")).strip()
#         item_name = " ".join(raw_item.split()).title()

#         if not item_name:
#             continue

#         # Find item in menu
#         menu_item = menu_lookup.get(item_name.lower())

#         if menu_item is None:
#             continue

#         # Normalize payment name
#         payment = " ".join(
#             str(row.get("payment", "")).strip().lower().split()
#         )

#         # Quantity
#         try:
#             qty = int(row.get("qty", 1))
#         except (ValueError, TypeError):
#             continue

#         if qty <= 0:
#             continue

#         # Price from menu
#         price = menu_item

#         # Handle menu lookup result
#         if isinstance(menu_item, dict):
#             price = menu_item.get("price", 0)

#         try:
#             price = float(price)
#         except (ValueError, TypeError):
#             continue

#         # Duplicate detection
#         order_id = row.get("order_id")
#         student_id = row.get("student_id")

#         duplicate_key = (
#             order_id,
#             student_id,
#             dt,
#             item_name.lower(),
#             qty,
#         )

#         if duplicate_key in seen:
#             continue

#         seen.add(duplicate_key)

#         # Final cleaned record
#         cleaned.append({
#             "order_id": order_id,
#             "student_id": student_id,
#             "item": item_name,
#             "qty": qty,
#             "payment": payment,
#             "price": price,
#             "ts": dt,
#         })

#     return cleaned


#         # 2. Tidy and validate item name against menu
#         raw_item = str(row.get("item") or row.get("item_name") or "").strip()
#         item_key = " ".join(raw_item.lower().split())
#         if item_key not in menu_lookup:
#             continue
#         canonical_item, unit_price = menu_lookup[item_key]

#         # 3. Validate quantity
#         raw_qty = row.get("quantity") if row.get("quantity") is not None else row.get("qty")
#         try:
#             qty = int(float(str(raw_qty).strip()))
#         except (TypeError, ValueError):
#             continue
#         if qty <= 0:
#             continue

#         # 4. Tidy payment method
#         raw_pay = str(row.get("payment_method") or row.get("payment") or "").strip()
#         if not raw_pay:
#             continue
#         pay_clean = PAYMENT_ALIASES.get(raw_pay.lower(), raw_pay.title())

#         # 5. Optional identifiers
#         order_id = str(row.get("order_id") or "").strip()
#         student_id = str(row.get("student_id") or row.get("student") or "").strip()

#         # 6. Deduplicate (by order_id if present, otherwise full normalized tuple)
#         dedup_key = (
#             order_id,
#             dt.isoformat(),
#             student_id,
#             canonical_item,
#             qty,
#             pay_clean,
#         )
#         if dedup_key in seen:
#             continue
#         seen.add(dedup_key)

#         cleaned.append(
#             {
#                 "order_id": order_id,
#                 "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
#                 "date": dt.strftime("%Y-%m-%d"),
#                 "hour": dt.hour,
#                 "student_id": student_id,
#                 "item": canonical_item,
#                 "quantity": qty,
#                 "price": round(unit_price, 2),
#                 "total": round(unit_price * qty, 2),
#                 "payment_method": pay_clean,
#             }
#         )

#     return cleaned


# def total_revenue(orders: list[dict[str, Any]]) -> float:
#     """Total money taken, in rupees, rounded to 2 decimals."""
#     total = sum(float(o["price"]) * int(o["quantity"]) for o in orders)
#     return round(total, 2)


# def top_items(orders: list[dict[str, Any]], n: int = 5) -> list[tuple[str, int]]:
#     """The n items sold most (by quantity), with their quantities."""
#     counts: Counter[str] = Counter()
#     for o in orders:
#         counts[o["item"]] += int(o["quantity"])
#     # Sort by quantity descending, then item name ascending for deterministic tie-breaking
#     ranked = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
#     return ranked[:n]


# def busiest_hour(orders: list[dict[str, Any]]) -> int | None:
#     """The hour of the day (0-23) with the most orders."""
#     if not orders:
#         return None
#     hour_counts: Counter[int] = Counter()
#     for o in orders:
#         if "hour" in o and o["hour"] is not None:
#             hour = int(o["hour"])
#         else:
#             dt = _parse_datetime(str(o.get("timestamp") or o.get("date") or ""))
#             if dt is None:
#                 continue
#             hour = dt.hour
#         hour_counts[hour] += 1
#     if not hour_counts:
#         return None
#     # Tie-break by earliest hour
#     return min(hour_counts.items(), key=lambda x: (-x[1], x[0]))[0]


# def revenue_by_day(orders: list[dict[str, Any]]) -> dict[str, float]:
#     """Money taken per day, as {'2026-08-14': 1234.5, ...}."""
#     daily: defaultdict[str, float] = defaultdict(float)
#     for o in orders:
#         day = str(o.get("date") or str(o.get("timestamp", ""))[:10])
#         daily[day] += float(o["price"]) * int(o["quantity"])
#     return {day: round(daily[day], 2) for day in sorted(daily)}




import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


DATE_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%d/%m/%Y %H:%M:%S",
    "%d/%m/%Y %H:%M",
    "%d-%m-%Y %H:%M:%S",
    "%d-%m-%Y %H:%M",
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%Y %H:%M",
    "%Y-%m-%d",
    "%d/%m/%Y",
)

PAYMENT_ALIASES = {
    "upi": "UPI",
    "gpay": "UPI",
    "phonepe": "UPI",
    "paytm": "UPI",
    "cash": "Cash",
    "card": "Card",
    "debit card": "Card",
    "credit card": "Card",
    "wallet": "Wallet",
}


def load_orders(path: str | Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_menu(path: str | Path) -> dict[str, dict[str, Any]]:
    menu = {}

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = (row.get("item") or row.get("name") or "").strip()

            if not name:
                continue

            menu[name.lower()] = {
                "item": name,
                "category": (row.get("category") or "Uncategorized").strip(),
                "price": float(row["price"]),
            }

    return menu


def _parse_datetime(raw: str) -> datetime | None:
    text = str(raw or "").strip()

    if not text:
        return None

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue

    return None


def _normalize_menu(menu: Any) -> dict[str, tuple[str, float]]:
    lookup = {}

    if isinstance(menu, dict):
        for key, value in menu.items():
            key = " ".join(str(key).split())
            if not key:
                continue

            if isinstance(value, dict):
                canonical = " ".join(
                    str(value.get("item") or value.get("name") or key).split()
                ).title()
                price = float(value["price"])
            else:
                canonical = key.title()
                price = float(value)

            lookup[key.lower()] = (canonical, price)

    elif isinstance(menu, list):
        for row in menu:
            name = " ".join(
                str(row.get("item") or row.get("name") or "").split()
            ).title()

            if name and "price" in row:
                lookup[name.lower()] = (name, float(row["price"]))

    return lookup


def clean(
    rows: list[dict[str, Any]],
    menu: Any
) -> list[dict[str, Any]]:

    menu_lookup = _normalize_menu(menu)
    seen = set()
    cleaned = []

    for row in rows:
        if not row:
            continue

        raw_dt = (
            row.get("timestamp")
            or row.get("datetime")
            or row.get("date")
            or row.get("ts")
            or ""
        )

        if isinstance(raw_dt, datetime):
            dt = raw_dt
        else:
            dt = _parse_datetime(str(raw_dt))

        if dt is None:
            continue

        raw_item = str(
            row.get("item") or row.get("item_name") or ""
        ).strip()

        item_key = " ".join(raw_item.lower().split())

        if item_key not in menu_lookup:
            continue

        canonical_item, unit_price = menu_lookup[item_key]

        raw_qty = (
            row.get("quantity")
            if row.get("quantity") is not None
            else row.get("qty", 1)
        )

        try:
            qty = int(float(str(raw_qty).strip()))
        except (TypeError, ValueError):
            continue

        if qty <= 0:
            continue

        raw_payment = str(
            row.get("payment_method") or row.get("payment") or ""
        ).strip()

        # payment = PAYMENT_ALIASES.get(
        #     raw_payment.lower(),
        #     raw_payment.title()
        # )

        payment = raw_payment.lower()

        order_id = str(row.get("order_id") or "").strip()
        student_id = str(
            row.get("student_id") or row.get("student") or ""
        ).strip()

        duplicate_key = (
            order_id,
            dt,
            student_id,
            canonical_item.lower(),
            qty,
            payment,
        )

        if duplicate_key in seen:
            continue

        seen.add(duplicate_key)

        cleaned.append({
            "order_id": order_id,
            "student_id": student_id,
            "item": canonical_item,
            "ts": dt,
            "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "date": dt.strftime("%Y-%m-%d"),
            "hour": dt.hour,
            "qty": qty,
            "quantity": qty,
            "payment": payment,
            "payment_method": payment,
            "price": round(unit_price, 2),
            "total": round(unit_price * qty, 2),
        })

    return cleaned


def total_revenue(orders: list[dict[str, Any]]) -> float:
    total = sum(
        float(o.get("price", 0))
        * int(o.get("quantity", o.get("qty", 1)))
        for o in orders
    )
    return round(total, 2)


def top_items(
    orders: list[dict[str, Any]],
    n: int = 5
) -> list[tuple[str, int]]:

    counts = Counter()

    for order in orders:
        item = order["item"]
        qty = int(order.get("quantity", order.get("qty", 1)))
        counts[item] += qty

    ranked = sorted(
        counts.items(),
        key=lambda x: (-x[1], x[0])
    )

    return ranked[:n]


def busiest_hour(orders: list[dict[str, Any]]) -> int | None:
    if not orders:
        return None

    counts = Counter()

    for order in orders:
        ts = order.get("ts")

        if isinstance(ts, datetime):
            hour = ts.hour
        elif order.get("hour") is not None:
            hour = int(order["hour"])
        else:
            dt = _parse_datetime(
                str(order.get("timestamp") or order.get("date") or "")
            )
            if dt is None:
                continue
            hour = dt.hour

        counts[hour] += 1

    if not counts:
        return None

    return min(
        counts.items(),
        key=lambda x: (-x[1], x[0])
    )[0]


def revenue_by_day(orders: list[dict[str, Any]]) -> dict[str, float]:
    daily = defaultdict(float)

    for order in orders:
        ts = order.get("ts")

        if isinstance(ts, datetime):
            day = ts.strftime("%Y-%m-%d")
        else:
            day = str(
                order.get("date")
                or str(order.get("timestamp", ""))[:10]
            )

        price = float(order.get("price", 0))
        qty = int(order.get("quantity", order.get("qty", 1)))

        daily[day] += price * qty

    return {
        day: round(daily[day], 2)
        for day in sorted(daily)
    }
