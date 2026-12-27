from app.database.connection import test_connection

from fastapi import FastAPI
from fastapi import Query
from sqlalchemy import text
from app.database.connection import engine
from fastapi import Depends
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.database.connection import get_db
from app.models import Restaurant
from app.schemas.restaurants import RestaurantResponse
from app.models import Dish
from app.schemas.dishes import DishResponse
from app.api.auth import router as auth_router
from app.api.cart import router as cart_router
from app.api.orders import router as orders_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router as chat_router

# Creating our FastAPI application
app = FastAPI(
    title="Twiggy Commerce API",
    description="Backend API for Twiggy food ordering application",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://twiggy-ai-lac.vercel.app",
        " https://twiggy-py56vwnr7-rishavprashar72-gmailcoms-projects.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(chat_router)
# First API endpoint


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy!",
        "status": "success"
    }


@app.get("/test-db")
def test_db():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"message": "Database connected successfully!"}
    except Exception as e:
        return {"message": "Database connection failed", "error": str(e)}


@app.get("/restaurants", response_model=list[RestaurantResponse])
def get_restaurants(db: Session = Depends(get_db)):

    restaurants = db.query(Restaurant).all()

    return restaurants


@app.get("/restaurants/search", response_model=list[RestaurantResponse])
def search_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Restaurant)

    if city:
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))

    if cuisine:
        query = query.filter(Restaurant.cuisine.ilike(f"%{cuisine}%"))

    return query.all()


@app.get("/restaurants/{restaurant_id}", response_model=RestaurantResponse)
def get_restaurant(restaurant_id: str, db: Session = Depends(get_db)):

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return restaurant


@app.get(
    "/restaurants/{restaurant_id}/menu",
    response_model=list[DishResponse]
)
def get_restaurant_menu(
    restaurant_id: str,
    db: Session = Depends(get_db)
):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    dishes = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    ).all()

    return dishes


@app.get("/dishes/search", response_model=list[DishResponse])
def search_dishes(
    restaurant_id: str | None = None,
    veg_type: str | None = None,
    max_price: float | None = None,
    jain_friendly: bool | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Dish)

    if restaurant_id:
        query = query.filter(Dish.restaurant_id == restaurant_id)

    if veg_type:
        query = query.filter(Dish.veg_type == veg_type.lower())

    if max_price is not None:
        query = query.filter(Dish.price <= max_price)

    if jain_friendly is not None:
        query = query.filter(Dish.jain_friendly == jain_friendly)

    return query.all()
