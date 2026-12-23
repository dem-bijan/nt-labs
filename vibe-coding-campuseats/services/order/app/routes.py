from collections import Counter
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.catalog import CatalogClient, get_catalog
from app.db import get_db
from app.errors import ApiError
from app.models import Order, OrderItem

router = APIRouter(prefix="/orders", tags=["orders"])

MAX_QUANTITY = 20
MAX_LINES = 30
MAX_ID = 2_147_483_647  # Postgres INTEGER


class OrderLineIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    menu_item_id: int = Field(strict=True, gt=0, le=MAX_ID)
    quantity: int = Field(strict=True, ge=1, le=MAX_QUANTITY)


class OrderIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    restaurant_id: int = Field(strict=True, gt=0, le=MAX_ID)
    items: list[OrderLineIn] = Field(min_length=1, max_length=MAX_LINES)


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    menu_item_id: int
    name: str
    unit_price_centimes: int
    quantity: int


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_id: int
    status: str
    total_centimes: int
    created_at: datetime
    items: list[OrderItemOut]


def current_user(
    x_user_id: Annotated[int | None, Header(gt=0, le=MAX_ID)] = None,
) -> int:
    if x_user_id is None:
        raise ApiError(401, "UNAUTHORIZED", "Missing X-User-Id header.")
    return x_user_id


@router.post(
    "",
    status_code=201,
    response_model=OrderOut,
    summary="Place an order",
    description=(
        "Creates an order for the calling user. Prices are read from the catalog "
        "service; a price sent by the client is rejected. Errors: 404 RESTAURANT_NOT_FOUND, "
        "422 MENU_ITEM_NOT_FOUND, 409 ITEM_UNAVAILABLE, 503 CATALOG_UNAVAILABLE."
    ),
)
def create_order(
    body: OrderIn,
    user_id: int = Depends(current_user),
    db: Session = Depends(get_db),
    catalog: CatalogClient = Depends(get_catalog),
) -> Order:
    menu = catalog.menu(body.restaurant_id)

    quantities: Counter[int] = Counter()
    for line in body.items:
        quantities[line.menu_item_id] += line.quantity

    order = Order(user_id=user_id, restaurant_id=body.restaurant_id, total_centimes=0)
    for item_id, quantity in quantities.items():
        item = menu.get(item_id)
        if item is None:
            raise ApiError(422, "MENU_ITEM_NOT_FOUND", f"Item {item_id} is not on this menu.")
        if not item["available"]:
            raise ApiError(409, "ITEM_UNAVAILABLE", f"{item['name']} is not available right now.")
        if quantity > MAX_QUANTITY:
            raise ApiError(422, "QUANTITY_TOO_HIGH", f"At most {MAX_QUANTITY} of one item.")
        order.items.append(
            OrderItem(
                menu_item_id=item_id,
                name=item["name"],
                unit_price_centimes=item["price_centimes"],
                quantity=quantity,
            )
        )
        order.total_centimes += item["price_centimes"] * quantity

    db.add(order)
    db.commit()
    return order


@router.get(
    "/mine",
    response_model=list[OrderOut],
    summary="My orders",
    description="Returns the calling user's orders with their status, newest first.",
)
def my_orders(user_id: int = Depends(current_user), db: Session = Depends(get_db)) -> list[Order]:
    query = (
        select(Order)
        .where(Order.user_id == user_id)
        .options(selectinload(Order.items))
        .order_by(Order.created_at.desc(), Order.id.desc())
    )
    return list(db.scalars(query))
