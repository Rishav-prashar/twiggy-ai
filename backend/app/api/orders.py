
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models import (
    Cart,
    Dish,
    OrderConfirmation,
    User,
    Order,
    OrderItem,
    Restaurant
)
from app.schemas.orders import (
    OrderPreviewResponse,
    OrderPreviewItem,
    PlaceOrderRequest,
    OrderResponse
)


router = APIRouter(prefix="/orders", tags=["Orders"])


def validate_dish_restrictions(dish: Dish, user: User):
    # Check allergies
    user_allergies = {
        allergy.strip().lower()
        for allergy in (user.allergies or [])
    }

    dish_allergens = {
        allergen.strip().lower()
        for allergen in (dish.allergens or [])
    }

    matched_allergies = user_allergies.intersection(dish_allergens)

    if matched_allergies:
        raise HTTPException(
            status_code=400,
            detail=(
                f"{dish.name} contains allergens that conflict "
                f"with your profile: {', '.join(sorted(matched_allergies))}"
            )
        )

    # Check dietary preferences
    preferences = {
        preference.strip().lower()
        for preference in (user.dietary_preferences or [])
    }

    if "vegetarian" in preferences and dish.veg_type.lower() != "veg":
        raise HTTPException(
            status_code=400,
            detail=f"{dish.name} does not meet your vegetarian preference"
        )

    if "jain" in preferences and not dish.jain_friendly:
        raise HTTPException(
            status_code=400,
            detail=f"{dish.name} is not marked as Jain-friendly"
        )


@router.post("/preview", response_model=OrderPreviewResponse)
def preview_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Find the user's cart
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart or not cart.items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    preview_items = []
    total_amount = Decimal("0.00")
    cart_snapshot = []

    # 2. Calculate each dish's subtotal
    for cart_item in cart.items:
        dish = db.query(Dish).filter(
            Dish.id == cart_item.dish_id
        ).first()

        if not dish:
            raise HTTPException(
                status_code=404,
                detail=f"Dish {cart_item.dish_id} not found"
            )

        # Enforce customer dietary restrictions
        validate_dish_restrictions(dish, current_user)

        # Validate restaurant availability
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            raise HTTPException(
                status_code=400,
                detail=f"Restaurant for {dish.name} is currently closed"
            )

        cart_snapshot.append({
            "dish_id": dish.id,
            "quantity": cart_item.quantity
        })

        unit_price = Decimal(str(dish.price))
        subtotal = unit_price * cart_item.quantity
        total_amount += subtotal

        preview_items.append(
            OrderPreviewItem(
                dish_id=dish.id,
                dish_name=dish.name,
                quantity=cart_item.quantity,
                unit_price=float(unit_price),
                subtotal=float(subtotal)
            )
        )

    # 3. Create a confirmation ID valid for 10 minutes
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    confirmation = OrderConfirmation(
        user_id=current_user.id,
        total_amount=total_amount,
        cart_snapshot=sorted(
            cart_snapshot,
            key=lambda item: item["dish_id"]
        ),
        expires_at=expires_at,
        is_used=False
    )

    db.add(confirmation)
    db.commit()
    db.refresh(confirmation)

    # 4. Return the order preview
    return OrderPreviewResponse(
        confirmation_id=confirmation.id,
        expires_at=confirmation.expires_at,
        items=preview_items,
        total_amount=float(total_amount),
        requires_extra_confirmation=total_amount > Decimal("2000")
    )


@router.post("/place", response_model=OrderResponse)
def place_order(
    order_data: PlaceOrderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Customer must explicitly confirm
    if not order_data.user_confirmed:
        raise HTTPException(
            status_code=400,
            detail="Order placement requires explicit confirmation"
        )

    # 2. Find the confirmation belonging to this user
    confirmation = db.query(OrderConfirmation).filter(
        OrderConfirmation.id == order_data.confirmation_id,
        OrderConfirmation.user_id == current_user.id
    ).first()

    if not confirmation:
        raise HTTPException(
            status_code=404,
            detail="Invalid confirmation ID"
        )

    # 3. Check expiry and reuse
    if confirmation.is_used:
        raise HTTPException(
            status_code=400,
            detail="This confirmation has already been used"
        )

    if confirmation.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Confirmation has expired. Preview your order again."
        )

    # 4. Retrieve the latest cart
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart or not cart.items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    # Compare current cart with original preview snapshot
    current_cart_snapshot = [
        {
            "dish_id": cart_item.dish_id,
            "quantity": cart_item.quantity
        }
        for cart_item in cart.items
    ]

    current_cart_snapshot = sorted(
        current_cart_snapshot,
        key=lambda item: item["dish_id"]
    )

    if current_cart_snapshot != confirmation.cart_snapshot:
        raise HTTPException(
            status_code=400,
            detail="Your cart has changed. Please preview your order again."
        )

    # 5. Revalidate dishes, restrictions, restaurants and prices
    total_amount = Decimal("0.00")
    order_items = []

    for cart_item in cart.items:
        dish = db.query(Dish).filter(
            Dish.id == cart_item.dish_id
        ).first()

        if not dish:
            raise HTTPException(
                status_code=404,
                detail=f"Dish {cart_item.dish_id} not found"
            )

        # Recheck restrictions at final placement
        validate_dish_restrictions(dish, current_user)

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            raise HTTPException(
                status_code=400,
                detail=f"Restaurant for {dish.name} is currently closed"
            )

        unit_price = Decimal(str(dish.price))
        subtotal = unit_price * cart_item.quantity
        total_amount += subtotal

        order_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": cart_item.quantity,
            "unit_price": unit_price,
            "subtotal": subtotal
        })

    # 6. Check whether the total changed after preview
    if total_amount != confirmation.total_amount:
        raise HTTPException(
            status_code=400,
            detail="Order total has changed. Please preview your order again."
        )

    # 7. Orders above ₹2000 need additional confirmation
    if (
        total_amount > Decimal("2000")
        and not order_data.high_value_confirmed
    ):
        raise HTTPException(
            status_code=400,
            detail="Additional confirmation required for orders above ₹2000"
        )

    # 8. Create the order
    new_order = Order(
        user_id=current_user.id,
        status="PLACED",
        total_amount=total_amount
    )

    db.add(new_order)
    db.flush()

    # 9. Save individual order items
    for item in order_items:
        db.add(OrderItem(
            order_id=new_order.id,
            dish_id=item["dish_id"],
            dish_name=item["dish_name"],
            quantity=item["quantity"],
            unit_price=item["unit_price"],
            subtotal=item["subtotal"]
        ))

    # 10. Mark confirmation as used and clear cart
    confirmation.is_used = True
    cart.items.clear()

    db.commit()
    db.refresh(new_order)

    return new_order


@router.get("/{order_id}", response_model=OrderResponse)
def track_order(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Order cannot be cancelled because its status is "
                f"{order.status}"
            )
        )

    order.status = "CANCELLED"

    db.commit()
    db.refresh(order)

    return order
