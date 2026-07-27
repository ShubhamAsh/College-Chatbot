"""
Flask web app for the College FAQ Chatbot.

Routes:
  GET  /            - chat interface
  POST /api/chat    - {"message": "..."} -> {"reply": "...", "matched_tag": "...", "confidence": 0.0}
"""

from flask import Flask, jsonify, render_template, request

from chatbot.model import CollegeChatbot

app = Flask(__name__)
bot = CollegeChatbot()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "message is required"}), 400

    result = bot.get_response(message)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
