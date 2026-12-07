
from datetime import timedelta
from collections import defaultdict

from canteen.analysis import load_menu, load_orders, clean
from canteen.forecast import mae

# Load cleaned data
menu = load_menu("data/menu.csv")
orders = clean(load_orders("data/orders.csv"), menu)

# Find the last 7 days
last_date = max(o["ts"].date() for o in orders)
first_date = min(o["ts"].date() for o in orders)

hidden_start = last_date - timedelta(days=6)
train_orders = [o for o in orders if o["ts"].date() < hidden_start]

# All menu items
items = sorted({o["item"] for o in orders})

# Create daily sales, including days with zero sales
daily = defaultdict(lambda: defaultdict(int))

for order in orders:
    daily[order["ts"].date()][order["item"]] += order["qty"]

def make_actual(start, end):
    result = {}
    date = start

    while date <= end:
        result[str(date)] = {
            item: daily[date][item] for item in items
        }
        date += timedelta(days=1)

    return result

actual = make_actual(hidden_start, last_date)

# Build historical daily sales from training data
history = defaultdict(lambda: defaultdict(int))

for order in train_orders:
    history[order["ts"].date()][order["item"]] += order["qty"]

train_start = first_date
train_end = hidden_start - timedelta(days=1)

history_dates = []
date = train_start

while date <= train_end:
    history_dates.append(date)
    date += timedelta(days=1)

# Method 1: Average of all previous same weekdays
def all_weekday_average():
    result = {}

    for target in actual:
        target_date = __import__("datetime").date.fromisoformat(target)
        predictions = {}

        for item in items:
            values = [
                history[d][item]
                for d in history_dates
                if d.weekday() == target_date.weekday()
            ]

            avg = sum(values) / len(values) if values else 0
            predictions[item] = max(0, int(round(avg)))

        result[target] = predictions

    return result

# Method 2: Average of the last four same weekdays
def recent_weekday_average():
    result = {}

    for target in actual:
        target_date = __import__("datetime").date.fromisoformat(target)
        predictions = {}

        for item in items:
            values = [
                history[d][item]
                for d in history_dates
                if d.weekday() == target_date.weekday()
            ][-4:]

            avg = sum(values) / len(values) if values else 0
            predictions[item] = max(0, int(round(avg)))

        result[target] = predictions

    return result

# Simple guess: same day in the previous week
def last_week_guess():
    result = {}

    for target in actual:
        target_date = __import__("datetime").date.fromisoformat(target)
        previous_date = target_date - timedelta(days=7)

        result[target] = {
            item: history[previous_date][item]
            for item in items
        }

    return result

# Compare all methods
baseline = last_week_guess()
method1 = all_weekday_average()
method2 = recent_weekday_average()

print("Training data:", train_start, "to", train_end)
print("Hidden week:", hidden_start, "to", last_date)

print("\nMAE RESULTS")
print("Simple guess:", round(mae(baseline, actual), 2))
print("All weekday average:", round(mae(method1, actual), 2))
print("Last four weekday average:", round(mae(method2, actual), 2))

# Weekday observations
weekday_names = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekday_sales = defaultdict(int)
weekday_count = defaultdict(int)

for date in history_dates:
    total = sum(history[date][item] for item in items)
    weekday_sales[date.weekday()] += total
    weekday_count[date.weekday()] += 1

print("\nAVERAGE SALES BY WEEKDAY")

for i, name in enumerate(weekday_names):
    average = weekday_sales[i] / weekday_count[i]
    print(name, ":", round(average, 2))

print("\nWEEKLY SALES TREND")

weekly = []

for start in range(0, len(history_dates), 7):
    week_dates = history_dates[start:start + 7]
    total = sum(
        history[d][item]
        for d in week_dates
        for item in items
    )
    weekly.append(total)
    print("Week", len(weekly), ":", total)
