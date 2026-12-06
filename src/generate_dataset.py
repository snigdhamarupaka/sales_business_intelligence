"""Generate a deterministic, fully synthetic retail sales star-schema dataset."""

from __future__ import annotations

import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset" / "raw"
RNG = random.Random(20261206)


def write_csv(name: str, rows: list[dict]) -> None:
    path = RAW / f"{name}.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    regions = [
        {"region_id": 1, "region_name": "North", "country": "United States"},
        {"region_id": 2, "region_name": "South", "country": "United States"},
        {"region_id": 3, "region_name": "East", "country": "United States"},
        {"region_id": 4, "region_name": "West", "country": "United States"},
        {"region_id": 5, "region_name": "Central", "country": "United States"},
    ]
    categories = [
        {"category_id": 1, "category_name": "Technology"},
        {"category_id": 2, "category_name": "Home & Living"},
        {"category_id": 3, "category_name": "Office Supplies"},
        {"category_id": 4, "category_name": "Outdoor"},
        {"category_id": 5, "category_name": "Fitness"},
    ]
    first_names = ["Avery", "Jordan", "Taylor", "Morgan", "Riley", "Casey", "Quinn", "Parker", "Reese", "Cameron", "Jamie", "Drew", "Skyler", "Rowan", "Alex", "Hayden"]
    last_names = ["Bennett", "Rivera", "Carter", "Brooks", "Patel", "Kim", "Murphy", "Diaz", "Foster", "Reed", "Price", "Ward", "Coleman", "Gray", "Bailey", "Ross"]
    segments = ["Consumer", "Corporate", "Small Business"]
    customers = []
    for customer_id in range(1, 501):
        customers.append({
            "customer_id": customer_id,
            "customer_name": f"{RNG.choice(first_names)} {RNG.choice(last_names)} {customer_id:03d}",
            "segment": RNG.choices(segments, weights=[58, 25, 17])[0],
            "region_id": RNG.choices([r["region_id"] for r in regions], weights=[19, 18, 22, 23, 18])[0],
            "signup_date": (date(2019, 1, 1) + timedelta(days=RNG.randrange(0, 2190))).isoformat(),
        })
    # A heavy-tailed propensity creates both occasional and frequent buyers.
    customer_order_weights = [RNG.choices([0.05, 0.5, 4.0], weights=[50, 35, 15])[0]
                              for _ in customers]
    category_products = {
        "Technology": [("Wireless Mouse", 28, 12), ("Monitor 27in", 249, 156), ("USB-C Hub", 58, 29), ("Laptop Stand", 72, 35), ("Noise-Cancel Headphones", 159, 87), ("Webcam HD", 89, 49), ("Mechanical Keyboard", 119, 62), ("Portable SSD", 139, 86), ("Router AX", 179, 112), ("Tablet 10in", 329, 226)],
        "Home & Living": [("Desk Lamp", 42, 18), ("Ergonomic Chair", 289, 178), ("Storage Shelf", 115, 67), ("Air Purifier", 199, 123), ("Cotton Bedding", 84, 37), ("Coffee Maker", 96, 48), ("Area Rug", 159, 83), ("Cookware Set", 138, 72), ("Smart Plug", 24, 10), ("Floor Mirror", 109, 55)],
        "Office Supplies": [("Printer Paper", 9, 4), ("Gel Pen Set", 14, 5), ("Desk Organizer", 32, 13), ("File Cabinet", 179, 111), ("Whiteboard", 74, 39), ("Ink Cartridge", 38, 22), ("Notebook Pack", 18, 7), ("Stapler Pro", 21, 9), ("Shipping Labels", 13, 5), ("Task Chair", 219, 136)],
        "Outdoor": [("Hiking Backpack", 89, 48), ("Camping Tent", 249, 159), ("Insulated Bottle", 32, 12), ("Trail Shoes", 129, 68), ("LED Lantern", 46, 22), ("Sleeping Bag", 119, 64), ("Trekking Poles", 59, 29), ("Portable Grill", 189, 121), ("Rain Jacket", 139, 74), ("Cooler 40qt", 99, 52)],
        "Fitness": [("Yoga Mat", 34, 13), ("Adjustable Dumbbells", 279, 183), ("Resistance Bands", 22, 7), ("Exercise Bike", 499, 349), ("Foam Roller", 29, 11), ("Smart Scale", 89, 46), ("Kettlebell 16kg", 69, 37), ("Jump Rope", 17, 5), ("Fitness Tracker", 149, 83), ("Bench Press", 399, 261)],
    }
    products = []
    pid = 1
    for category in categories:
        for product_name, price, cost in category_products[category["category_name"]]:
            products.append({
                "product_id": pid,
                "product_name": product_name,
                "category_id": category["category_id"],
                "unit_price": price,
                "unit_cost": cost,
            })
            pid += 1

    orders = []
    details = []
    start = date(2021, 1, 1)
    days = 1826  # 2021-01-01 through 2025-12-31, inclusive
    product_weights = [1.0] * len(products)
    # Select a small, realistic group of products with a multi-year demand decline.
    declining_ids = {3, 8, 17, 29, 44}
    for order_id in range(1, 9001):
        order_date = start + timedelta(days=RNG.randrange(days))
        customer = RNG.choices(customers, weights=customer_order_weights, k=1)[0]
        status = RNG.choices(["Completed", "Returned", "Cancelled"], weights=[93, 4, 3])[0]
        season = 1.0 + 0.18 * math.sin((order_date.month - 1) * 2 * math.pi / 12)
        year_lift = 1.0 + 0.045 * (order_date.year - 2021)
        orders.append({
            "order_id": order_id,
            "customer_id": customer["customer_id"],
            "order_date": order_date.isoformat(),
            "status": status,
            "sales_channel": RNG.choices(["Online", "Store", "Marketplace"], weights=[55, 30, 15])[0],
        })
        count = RNG.choices([1, 2, 3], weights=[66, 27, 7])[0]
        chosen = set()
        for _ in range(count):
            year_factor = {2021: 1.0, 2022: 0.95, 2023: 0.82, 2024: 0.70, 2025: 0.52}.get(order_date.year, 1.0)
            weights = [product_weights[i] * (year_factor if (i + 1) in declining_ids else 1) for i in range(len(products))]
            candidates = [i for i in range(len(products)) if i not in chosen]
            idx = RNG.choices(candidates, weights=[weights[i] for i in candidates])[0]
            chosen.add(idx)
            product = products[idx]
            quantity = RNG.choices([1, 2, 3, 4, 5], weights=[52, 26, 13, 6, 3])[0]
            segment_factor = {"Consumer": 1.0, "Corporate": 1.12, "Small Business": 1.06}[customer["segment"]]
            promo = RNG.choices([0, 0.05, 0.10, 0.15, 0.20, 0.30], weights=[43, 14, 20, 12, 8, 3])[0]
            # Discounting is more common on low-margin items to create a measurable
            # margin trade-off without making every discounted line unprofitable.
            if product["unit_price"] <= 40 and RNG.random() < 0.35:
                promo = min(0.30, promo + 0.10)
            details.append({
                "order_detail_id": len(details) + 1,
                "order_id": order_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": round(product["unit_price"] * segment_factor * year_lift * season, 2),
                "unit_cost": product["unit_cost"],
                "discount_pct": promo,
            })

    for filename, rows in [
        ("regions", regions), ("categories", categories), ("customers", customers),
        ("products", products), ("orders", orders), ("order_details", details),
    ]:
        write_csv(filename, rows)
    print(f"Generated {len(customers):,} customers, {len(products):,} products, "
          f"{len(orders):,} orders and {len(details):,} order lines in {RAW}")


if __name__ == "__main__":
    main()
