from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.get("/")
def home():
    return jsonify({"message": "Backend working!"})

if __name__ == "__main__":
    app.run(debug=True, port=5555)
