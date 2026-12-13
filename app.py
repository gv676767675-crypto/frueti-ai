
import os
from flask import Flask, request, jsonify
from openai import OpenAI
from functools import wraps

app = Flask(__name__)

client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY")
)

FRUETI_KEY = os.environ.get("FRUETI_API_KEY")
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")


def authorized(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        key = request.headers.get("Authorization", "")
        if not FRUETI_KEY or key != f"Bearer {FRUETI_KEY}":
            return jsonify({"error": "Invalid API key"}), 401
        return f(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    return jsonify({
        "name": "Frueti AI API",
        "status": "online",
        "version": "1.0"
    })


@app.route("/v1/models", methods=["GET"])
@authorized
def models():
    return jsonify({
        "object": "list",
        "data": [
            {"id": MODEL, "object": "model"}
        ]
    })


@app.route("/v1/chat/completions", methods=["POST"])
@authorized
def chat():
    try:
        data = request.get_json(silent=True) or {}
        messages = data.get("messages", [])

        if not messages:
            return jsonify({"error": "Messages required"}), 400

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )

        return jsonify(response.model_dump())

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

