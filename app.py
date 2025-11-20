from flask import Flask, jsonify
from flask_cors import CORS
from models import db 
from models import Category, Item, Order, OrderItem
from flask_migrate import Migrate

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///food.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    return app

app = create_app()
migrate = Migrate(app, db)

CORS(app)

@app.get("/")
def home():
    return jsonify({"message": "Backend working!"})

 
@app.get("/categories")
def get_categories():
    categories = Category.query.all()
    categories_data = []
    for category in categories:
        categories_data.append({
            "id": category.id,
            "name": category.name,
            "start_time": category.start_time,
            "end_time": category.end_time
        })
    return jsonify(categories_data)

@app.get("/items")
def get_items():
    items = Item.query.all()
    items_data = []
    for item in items:
        items_data.append({ 
            "id": item.id,
            "name": item.name,
            "price": item.price,
            "image_url": item.image_url,
            "category_id": item.category_id
        })
    return jsonify(items_data)  

@app.get("/orders")
def get_orders():
    orders = Order.query.all()
    orders_data = []
    for order in orders:
        orders_data.append({    
            "id": order.id,
            "total_price": order.total_price,
            "status": order.status,
            "created_at": order.created_at.isoformat()
        })

@app.get("/order_items")
def get_order_items():
    order_items = OrderItem.query.all()
    order_items_data = []
    for order_item in order_items:
        order_items_data.append({
            "id": order_item.id,
            "order_id": order_item.order_id,
            "item_id": order_item.item_id,
            "quantity": order_item.quantity,
            "price_at_time": order_item.price_at_time
        })
    return jsonify(order_items_data)

if __name__ == "__main__":
    app.run(debug=True, port=5555)
