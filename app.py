import json
import logging
import time
import uuid

from flask import Flask, g, has_request_context, jsonify, request
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
)

from chatbot import chat_with_bot


class JsonFormatter(logging.Formatter):
    """Format application logs as JSON."""

    def format(self, record):
        trace_id = (
            getattr(g, "trace_id", "system") if has_request_context() else "system"
        )

        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
            "trace_id": trace_id,
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())

logging.basicConfig(
    level=logging.DEBUG,
    handlers=[handler],
    force=True,
)

logger = logging.getLogger(__name__)

werkzeug_logger = logging.getLogger("werkzeug")
werkzeug_logger.handlers = [handler]
werkzeug_logger.propagate = False
werkzeug_logger.setLevel(logging.WARNING)
werkzeug_logger.disabled = True

app = Flask(__name__)
REGISTRY = CollectorRegistry()
chat_history_ids = None


# 1. Count HTTP requests by method, endpoint and status code.
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"],
    registry=REGISTRY,
)

# 2. Measure HTTP request duration.
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "Duration of HTTP requests in seconds",
    ["method", "endpoint"],
    registry=REGISTRY,
)

# 3. Count chatbot responses by response type.
CHATBOT_RESPONSES = Counter(
    "therabot_responses_total",
    "Total number of chatbot responses",
    ["response_type"],
    registry=REGISTRY,
)


@app.before_request
def start_timer():
    """Initialize request tracking and measure request duration."""
    g.trace_id = uuid.uuid4().hex

    if request.endpoint != "metrics":
        g.start_time = time.perf_counter()

    logger.info("Request started.")


@app.after_request
def record_metrics(response):
    """Record HTTP request count, duration and trace ID."""
    if request.endpoint != "metrics":
        endpoint = request.endpoint or "unknown"
        duration = time.perf_counter() - g.start_time

        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(response.status_code),
        ).inc()

        REQUEST_DURATION.labels(
            method=request.method,
            endpoint=endpoint,
        ).observe(duration)

    response.headers["X-Trace-ID"] = g.trace_id

    logger.info(
        "Request completed with status %s.",
        response.status_code,
    )

    return response


@app.route("/metrics", methods=["GET"])
def metrics():
    """Expose application metrics in Prometheus format."""
    return generate_latest(REGISTRY), 200, {"Content-Type": CONTENT_TYPE_LATEST}


# Custom, empathetic scripted replies.
empathy_lookup = {
    "stress": (
        "I'm sorry to hear you're feeling stressed. "
        "Taking deep breaths or a short walk can sometimes help. "
        "Want to talk more about it?"
    ),
    "anxious": (
        "When you're feeling anxious, it can help to slow down "
        "and breathe deeply. Do you want to share more about "
        "what's making you anxious?"
    ),
    "calm down": (
        "Try a deep breathing exercise: Inhale slowly for 4 counts, "
        "hold for 4, exhale for 4. I'm here for you."
    ),
    "feel better": (
        "Taking care of yourself when you're down is important. "
        "Can I suggest trying a favorite hobby or calling a friend?"
    ),
    "relax": (
        "Listening to calming music, gentle exercise, or mindfulness "
        "can help you relax. How are you feeling right now?"
    ),
    "sad": (
        "It's okay to feel sad sometimes. "
        "If you want to talk about it, I'm here to listen."
    ),
    "positive": (
        "Remember, even small steps count. "
        "Celebrate little victories and be kind to yourself."
    ),
}


@app.route("/chat", methods=["POST"])
def chat():
    """Process a chat request and return the chatbot response."""
    global chat_history_ids

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("message"), str):
        logger.warning("Received an invalid chat request.")
        return jsonify({"error": "A valid message is required."}), 400

    user_msg = data["message"].strip().lower()

    if not user_msg:
        logger.warning("Received an empty chat message.")
        return jsonify({"error": "Message cannot be empty."}), 400

    logger.info("Received a chat request.")

    # Check for predefined responses.
    for key, response in empathy_lookup.items():
        if key in user_msg:
            logger.debug(
                "Predefined response selected for trigger '%s'.",
                key,
            )
            CHATBOT_RESPONSES.labels(response_type="predefined").inc()
            return jsonify({"reply": response})

    # Generate a response using the chatbot model.
    logger.debug("No predefined trigger matched. Calling the chatbot model.")

    try:
        reply, chat_history_ids = chat_with_bot(user_msg, chat_history_ids)

        if not reply.strip():
            logger.warning("The chatbot returned an empty response.")
            reply = "I'm here to listen whenever you want to share."

        CHATBOT_RESPONSES.labels(response_type="model").inc()
        return jsonify({"reply": reply})

    except Exception:
        logger.exception("Chatbot response generation failed.")
        return jsonify({"error": "Unable to generate a response."}), 500


if __name__ == "__main__":
    try:
        logger.info("Starting the TheraBot backend.")
        app.run(
            host="0.0.0.0",
            port=5000,
            debug=False,
        )
    except Exception:
        logger.critical(
            "The TheraBot backend failed to start.",
            exc_info=True,
        )
        raise
