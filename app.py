from flask import Flask, jsonify, request
from flask_cors import CORS
from models import db, Category, Item, Order, OrderItem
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

# -------------------------
# GET ROUTES
# -------------------------

@app.get("/categories")
def get_categories():
    categories = Category.query.all()
    return jsonify([
        {
            "id": c.id,
            "name": c.name,
            "start_time": c.start_time,
            "end_time": c.end_time
        } for c in categories
    ])

@app.get("/items")
def get_items():
    items = Item.query.all()
    return jsonify([
        {
            "id": i.id,
            "name": i.name,
            "price": i.price,
            "image_url": i.image_url,
            "category_id": i.category_id
        } for i in items
    ])

@app.get("/orders")
def get_orders():
    orders = Order.query.all()
    return jsonify([
        {
            "id": o.id,
            "total_price": o.total_price,
            "status": o.status,
            "created_at": o.created_at.isoformat()
        } for o in orders
    ])

@app.get("/order_items")
def get_order_items():
    items = OrderItem.query.all()
    return jsonify([
        {
            "id": oi.id,
            "order_id": oi.order_id,
            "item_id": oi.item_id,
            "quantity": oi.quantity,
            "price_at_time": oi.price_at_time
        } for oi in items
    ])

# -------------------------
# POST ROUTES (CREATE)
# -------------------------

@app.post("/categories")
def create_category():
    data = request.get_json()
    category = Category(
        name=data.get("name"),
        start_time=data.get("start_time"),
        end_time=data.get("end_time")
    )
    db.session.add(category)
    db.session.commit()
    return jsonify({"message": "Category created", "id": category.id}), 201

@app.post("/items")
def create_item():
    data = request.get_json()
    item = Item(
        name=data.get("name"),
        price=data.get("price"),
        image_url=data.get("image_url"),
        category_id=data.get("category_id")
    )
    db.session.add(item)
    db.session.commit()
    return jsonify({"message": "Item created", "id": item.id}), 201

@app.post("/orders")
def create_order():
    data = request.get_json()
    order = Order(
        total_price=data.get("total_price", 0),
        status=data.get("status", "pending")
    )
    db.session.add(order)
    db.session.commit()
    return jsonify({"message": "Order created", "id": order.id}), 201

@app.post("/order_items")
def add_order_item():
    data = request.get_json()
    item_id = data.get("item_id")
    quantity = data.get("quantity", 1)
    order_id = data.get("order_id")

    item = Item.query.get_or_404(item_id)

    # 1. Create order automatically if not provided
    if not order_id:
        order = Order(status="pending")
        db.session.add(order)
        db.session.commit()
    else:
        order = Order.query.get_or_404(order_id)

    # 2. Create order item
    order_item = OrderItem(
        order_id=order.id,
        item_id=item.id,
        quantity=quantity,
        price_at_time=item.price  # snapshot of price at moment of adding
    )
    db.session.add(order_item)
    db.session.commit()

    # 3. Recalculate total
    calculate_order_total(order)

    return jsonify(serialize_order(order)), 201

# -------------------------
# PUT / PATCH ROUTES (UPDATE)
# -------------------------

@app.patch("/orders/<int:order_id>")
def update_order(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.get_json()

    # Only status should change manually
    if "status" in data:
        order.status = data["status"]

    db.session.commit()

    return jsonify(serialize_order(order))

@app.patch("/order_items/<int:order_item_id>")
def update_order_item(order_item_id):
    oi = OrderItem.query.get_or_404(order_item_id)
    data = request.get_json()

    if "quantity" in data:
        oi.quantity = data["quantity"]

    db.session.commit()

    calculate_order_total(oi.order)

    return jsonify(serialize_order(oi.order))

# -------------------------
# DELETE ROUTES
# -------------------------

@app.delete("/orders/<int:id>")
def delete_order(id):
    order = Order.query.get_or_404(id)
    db.session.delete(order)
    db.session.commit()
    return jsonify({"message": "Order deleted"})

@app.delete("/order_items/<int:order_item_id>")
def delete_order_item(order_item_id):
    oi = OrderItem.query.get_or_404(order_item_id)
    order = oi.order

    db.session.delete(oi)
    db.session.commit()

    calculate_order_total(order)

    return jsonify(serialize_order(order))

@app.delete("/items/<int:id>")
def delete_item(id):
    item = Item.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Item deleted"})

@app.delete("/categories/<int:id>")
def delete_category(id):
    category = Category.query.get_or_404(id)
    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": "Category deleted"})

##Calculating functions 
def calculate_order_total(order):
    total = 0
    for oi in order.order_items:
        total += oi.quantity * oi.price_at_time
    order.total_price = total
    db.session.commit()
    return total

def serialize_order(order):
    return {
        "id": order.id,
        "total_price": order.total_price,
        "status": order.status,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "order_item_id": oi.id,
                "item_id": oi.item.id,
                "item_name": oi.item.name,
                "item_price": oi.price_at_time,
                "quantity": oi.quantity,
                "subtotal": oi.quantity * oi.price_at_time
            }
            for oi in order.order_items
        ]
    }




if __name__ == "__main__":
    app.run(debug=True, port=5555)
