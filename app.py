"""Flask server: shows the webpage and provides the chat API."""
import os

from flask import Flask, jsonify, render_template, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.middleware.proxy_fix import ProxyFix

from chatbot import get_answer

app = Flask(__name__)
MAX_LENGTH = 500  # longest question we accept
MAX_HISTORY = 8  # questions we look at (the page sends at most 8)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # largest request (16 KB)

# Trust X-Forwarded-For only when you say there is a proxy in front.
# Otherwise anyone could send that header and fake their IP address.
if os.environ.get("TRUST_PROXY") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)
limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")


# Tell the browser to only load files from this site and not to frame it
@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'; "
        "form-action 'self'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Page not found."}), 404


@app.errorhandler(405)
def wrong_method(error):
    return jsonify({"error": "That request method is not allowed."}), 405


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Something went wrong on the server."}), 500


@app.errorhandler(413)
def too_large(error):
    return jsonify({"error": "That message is too large."}), 413


@app.errorhandler(429)
def too_many(error):
    return jsonify({"error": "Too many questions. Please wait a minute."}), 429


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
@limiter.limit("45 per minute")
def chat():
    # The frontend sends: {"messages": [{"role": "user", "content": "..."}]}
    try:
        data = request.get_json(silent=True)
    except RecursionError:  # JSON nested thousands of levels deep
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("messages"), list):
        return jsonify({"error": "Send JSON with a 'messages' list."}), 400

    # Keep only the text of the user's messages
    questions = [
        message["content"].strip()
        for message in data["messages"]
        if isinstance(message, dict)
        and message.get("role") == "user"
        and isinstance(message.get("content"), str)
    ]

    if not questions or not questions[-1]:
        return jsonify({"error": "Please type a question."}), 400
    if len(questions[-1]) > MAX_LENGTH:
        return jsonify({"error": "Your question is too long."}), 400

    question = questions[-1]
    # Old questions are limited too, so one request cannot keep the server busy
    earlier = [q[:MAX_LENGTH] for q in questions[-MAX_HISTORY:-1]]

    try:
        reply = get_answer(question, earlier)
    except Exception:
        app.logger.exception("Could not create an answer")  # details in terminal
        return jsonify({"error": "Something went wrong on the server."}), 500

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=False)