
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import Cart, CartItem, Dish, User
from app.schemas.cart import CartItemCreate, CartResponse
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/cart", tags=["Cart"])


def build_cart_response(db: Session, cart: Cart):
    cart_rows = (
        db.query(CartItem, Dish)
        .join(Dish, Dish.id == CartItem.dish_id)
        .filter(CartItem.cart_id == cart.id)
        .all()
    )

    items = []
    total_amount = Decimal("0.00")

    for cart_item, dish in cart_rows:
        unit_price = Decimal(str(dish.price))
        subtotal = unit_price * cart_item.quantity
        total_amount += subtotal

        items.append({
            "id": cart_item.id,
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": cart_item.quantity,
            "unit_price": float(unit_price),
            "subtotal": float(subtotal),
        })

    return {
        "id": cart.id,
        "user_id": cart.user_id,
        "items": items,
        "total_amount": float(total_amount),
    }


@router.get("/", response_model=CartResponse)
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        cart = Cart(user_id=current_user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    return build_cart_response(db, cart)


@router.post("/items", response_model=CartResponse)
def add_to_cart(
    item_data: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dish = db.query(Dish).filter(
        Dish.id == item_data.dish_id
    ).first()

    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")

    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        cart = Cart(user_id=current_user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == item_data.dish_id
    ).first()

    if cart_item:
        cart_item.quantity += item_data.quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            dish_id=item_data.dish_id,
            quantity=item_data.quantity
        )
        db.add(cart_item)

    db.commit()

    return build_cart_response(db, cart)


@router.delete("/items/{dish_id}", response_model=CartResponse)
def remove_from_cart(
    dish_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Dish not found in your cart"
        )

    db.delete(cart_item)
    db.commit()

    return build_cart_response(db, cart)
