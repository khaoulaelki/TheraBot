import importlib
import sys
import types

import pytest


@pytest.fixture
def client(monkeypatch):
    # Simulate the chatbot module to avoid loading the AI model
    fake_chatbot = types.ModuleType("chatbot")

    def fake_chat_with_bot(user_input, chat_history_ids=None):
        return "Mock chatbot response", None

    fake_chatbot.chat_with_bot = fake_chat_with_bot

    monkeypatch.setitem(sys.modules, "chatbot", fake_chatbot)
    sys.modules.pop("app", None)

    app_module = importlib.import_module("app")
    app_module.app.config["TESTING"] = True
    app_module.chat_history_ids = None

    yield app_module.app.test_client()

    sys.modules.pop("app", None)


def test_stress_message(client):
    response = client.post("/chat", json={"message": "I feel stressed"})

    assert response.status_code == 200
    assert "stressed" in response.json["reply"]


def test_default_chatbot_response(client):
    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 200
    assert response.json["reply"] == "Mock chatbot response"


def test_empty_message_returns_400(client):
    response = client.post("/chat", json={"message": ""})

    assert response.status_code == 400
    assert response.json["error"] == "Message cannot be empty."


def test_invalid_request_returns_400(client):
    response = client.post("/chat", json={})

    assert response.status_code == 400
    assert response.json["error"] == "A valid message is required."


def test_chatbot_failure_returns_500(client, monkeypatch, caplog):
    import logging

    import app as app_module

    def failing_chatbot(user_input, chat_history_ids=None):
        raise RuntimeError("Model unavailable")

    monkeypatch.setattr(app_module, "chat_with_bot", failing_chatbot)

    with caplog.at_level(logging.ERROR):
        response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 500
    assert response.json["error"] == "Unable to generate a response."
    assert "Chatbot response generation failed." in caplog.text
