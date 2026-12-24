
from sqlalchemy import String, Text, Float, Boolean, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Restaurant(Base):

    __tablename__ = "restaurants"

    id: Mapped[str] = mapped_column(
        String(4),
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    city: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    cuisine: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    lat: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    lng: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    rating: Mapped[float] = mapped_column(
        Numeric(2, 1),
        nullable=False
    )

    open_hours: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    is_open: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False
    )

    price_band: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    dishes: Mapped[list["Dish"]] = relationship(
        back_populates="restaurant"
    )
