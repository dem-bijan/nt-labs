from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MenuItem, Restaurant

RESTAURANTS = [
    (
        "Cafeteria Al Irfane",
        "Main building",
        [("Tajine poulet", 3500, True), ("Harira", 1200, True), ("Salade marocaine", 1500, False)],
    ),
    (
        "Pizza Corner",
        "Student residence",
        [("Margherita", 4500, True), ("Pizza thon", 5000, True), ("Coca 33cl", 800, True)],
    ),
]


def seed_demo_data(db: Session) -> None:
    if db.scalar(select(Restaurant.id).limit(1)) is not None:
        return
    for name, location, items in RESTAURANTS:
        restaurant = Restaurant(name=name, location=location)
        restaurant.items = [MenuItem(name=n, price_centimes=p, available=a) for n, p, a in items]
        db.add(restaurant)
    db.commit()
