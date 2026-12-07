from fastapi import FastAPI, HTTPException
from pathlib import Path
from canteen.analysis import (
    load_orders,
    load_menu,
    clean,
    total_revenue,
    top_items,
    busiest_hour,
)

app = FastAPI(title="Canteen Waste & Sales API")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _get_cleaned_orders():
    raw_orders = load_orders(DATA_DIR / "orders.csv")
    menu = load_menu(DATA_DIR / "menu.csv")
    return clean(raw_orders, menu)


@app.get("/summary")
def get_summary():
    orders = _get_cleaned_orders()
    return {
        "total_revenue": total_revenue(orders),
        "busiest_hour": busiest_hour(orders),
        "top_items": [
            {"item": name, "quantity": qty} for name, qty in top_items(orders, n=3)
        ],
    }


@app.get("/items/{name}")
def get_item_stats(name: str):
    orders = _get_cleaned_orders()
    target = name.strip().lower()
    matched = [o for o in orders if o["item"].lower() == target]
    if not matched:
        raise HTTPException(status_code=404, detail=f"Item '{name}' not found in orders")

    qty_sold = sum(int(o["quantity"]) for o in matched)
    revenue = round(sum(float(o["price"]) * int(o["quantity"]) for o in matched), 2)
    return {
        "item": matched[0]["item"],
        "quantity_sold": qty_sold,
        "revenue": revenue,
    }