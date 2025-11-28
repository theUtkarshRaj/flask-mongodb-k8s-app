import os
from datetime import datetime

from flask import Flask, jsonify, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError

try:
    from dotenv import load_dotenv

    load_dotenv()
except ModuleNotFoundError:
    # Falling back to plain environment variables if python-dotenv is missing.
    pass

app = Flask(__name__)


def build_mongo_uri() -> str:
    """Construct a MongoDB connection string with optional authentication."""
    uri = os.getenv("MONGODB_URI")
    if uri:
        return uri

    host = os.getenv("MONGODB_HOST", "localhost")
    port = os.getenv("MONGODB_PORT", "27017")
    username = os.getenv("MONGODB_USERNAME")
    password = os.getenv("MONGODB_PASSWORD")
    auth_db = os.getenv("MONGODB_AUTH_DB", "admin")

    if username and password:
        return f"mongodb://{username}:{password}@{host}:{port}/?authSource={auth_db}"

    return f"mongodb://{host}:{port}/"


def get_collection():
    """Return the MongoDB collection configured via environment variables."""
    client = MongoClient(
        build_mongo_uri(),
        serverSelectionTimeoutMS=5000,
        retryWrites=True,
    )
    db_name = os.getenv("MONGODB_DATABASE", "flask_db")
    collection_name = os.getenv("MONGODB_COLLECTION", "data")
    return client[db_name][collection_name]


collection = get_collection()


@app.route("/")
def index():
    current_time = datetime.utcnow().isoformat()
    return f"Welcome to the Flask app! The current time is: {current_time}", 200


@app.route("/data", methods=["GET", "POST"])
def data():
    if request.method == "POST":
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "JSON body must be an object"}), 400

        try:
            collection.insert_one(payload)
        except PyMongoError as exc:
            app.logger.exception("Failed to insert document")
            return jsonify({"error": "Failed to insert data", "details": str(exc)}), 500

        return jsonify({"status": "Data inserted"}), 201

    documents = list(collection.find({}, {"_id": 0}))
    return jsonify(documents), 200


@app.route("/healthz")
def healthz():
    try:
        collection.database.client.admin.command("ping")
        return jsonify({"status": "ok"}), 200
    except PyMongoError as exc:
        return jsonify({"status": "error", "details": str(exc)}), 500


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host=host, port=port, debug=debug)



