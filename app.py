from flask import Flask, jsonify
from flask_cors import CORS
from models import db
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

if __name__ == "__main__":
    app.run(debug=True, port=5555)
