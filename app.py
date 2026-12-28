import logging

from flask import Flask, jsonify, request

from chatbot import chat_with_bot

# Configure application logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

app = Flask(__name__)
chat_history_ids = None

# Custom, empathetic scripted replies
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
    """Process a chat request and return the chatbot response.

    Validates the incoming message, checks for predefined empathetic
    responses, and calls the chatbot model when no trigger matches.

    Returns:
        A JSON response containing the chatbot reply or an error.
    """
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

    # Check for predefined responses
    for key, response in empathy_lookup.items():
        if key in user_msg:
            logger.debug("Predefined response selected for trigger '%s'.", key)
            return jsonify({"reply": response})

    # Generate a response using the chatbot model
    logger.debug("No predefined trigger matched. Calling the chatbot model.")

    try:
        reply, chat_history_ids = chat_with_bot(user_msg, chat_history_ids)

        if not reply.strip():
            logger.warning("The chatbot returned an empty response.")
            reply = "I'm here to listen whenever you want to share."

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
        logger.critical("The TheraBot backend failed to start.", exc_info=True)
        raise
