
from sqlalchemy import String, Integer, Boolean, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Dish(Base):

    __tablename__ = "dishes"

    id: Mapped[str] = mapped_column(
        String(5),
        primary_key=True
    )

    restaurant_id: Mapped[str] = mapped_column(
        String(4),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    veg_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    jain_friendly: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False
    )

    spice_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    allergens: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        nullable=False
    )

    price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    prep_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    rating: Mapped[float] = mapped_column(
        Numeric(2, 1),
        nullable=False
    )

    restaurant: Mapped["Restaurant"] = relationship(
        back_populates="dishes"
    )
