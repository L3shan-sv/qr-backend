from app import app
from models import db, Category, Item
from faker import Faker
import random

fake = Faker()

with app.app_context():
    print("Dropping tables...")
    db.drop_all()

    print("Creating tables...")
    db.create_all()

    # Create Categories
    categories = [
        Category(name="Breakfast", start_time="06:00", end_time="11:00"),
        Category(name="Lunch", start_time="11:00", end_time="15:00"),
        Category(name="Dinner", start_time="17:00", end_time="22:00"),
        Category(name="Drinks", start_time="00:00", end_time="23:59"),
    ]

    db.session.add_all(categories)
    db.session.commit()

    # Generate Items with Faker
    print("Generating items...")

    food_names = [
        "Pancakes", "Omelette", "Chicken Rice", "Beef Stew",
        "Pizza", "Burger", "Juice", "Milkshake", "Samosa",
        "Chapati", "Fries", "Soda", "Tea", "Coffee", "Sandwich"
    ]

    image_placeholders = [
        "/images/food1.png",
        "/images/food2.png",
        "/images/food3.png",
        "/images/food4.png"
    ]

    items_to_add = []

    for category in categories:
        # Generate 5 random items per category
        for _ in range(5):
            item = Item(
                name=random.choice(food_names),
                price=round(random.uniform(150, 1000), 2),
                image_url=random.choice(image_placeholders),
                category_id=category.id
            )
            items_to_add.append(item)

    db.session.add_all(items_to_add)
    db.session.commit()

    print("Seed data inserted successfully!")
