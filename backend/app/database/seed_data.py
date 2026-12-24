import json
from pathlib import Path

from sqlalchemy.dialects.postgresql import insert

from app.database.connection import SessionLocal
from app.models import Restaurant, Dish


# Locate the data folder
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"


# Load JSON files
with open(DATA_DIR / "restaurants.json", "r", encoding="utf-8") as file:
    restaurants_data = json.load(file)

with open(DATA_DIR / "dishes.json", "r", encoding="utf-8") as file:
    dishes_data = json.load(file)


# Insert data into PostgreSQL
def seed_database():
    with SessionLocal() as db:
        with db.begin():

            # Insert restaurants first
            db.execute(
                insert(Restaurant).on_conflict_do_nothing(
                    index_elements=["id"]
                ),
                restaurants_data
            )

            # Insert dishes next
            db.execute(
                insert(Dish).on_conflict_do_nothing(
                    index_elements=["id"]
                ),
                dishes_data
            )

    print("Dataset imported successfully!")
    print(f"Restaurants: {len(restaurants_data)}")
    print(f"Dishes: {len(dishes_data)}")


if __name__ == "__main__":
    seed_database()
