from app.database.connection import engine
from app.models.base import Base
from app.models import (
    Restaurant,
    Dish,
    User,
    Cart,
    CartItem,
    Order,
    OrderItem,
    OrderConfirmation,
    Conversation,
    ChatMessage
)


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()
