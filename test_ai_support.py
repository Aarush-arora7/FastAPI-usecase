import json
import httpx
from groq import APIConnectionError
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_ai_support_rejects_empty_request():
    with patch("main.Groq") as mock_groq:
        response = client.post("/ai-support", json={})

        assert response.status_code == 422
        mock_groq.assert_not_called()


def test_ai_support_returns_valid_reply():
    fake_answer = {
        "category": "delivery",
        "reply": "Please contact the store's support team for shipment details.",
    }
    fake_message = SimpleNamespace(content=json.dumps(fake_answer))
    fake_completion = SimpleNamespace(
        choices=[SimpleNamespace(message=fake_message)]
    )

    with patch("main.Groq") as mock_groq:
        create_completion = mock_groq.return_value.chat.completions.create
        create_completion.return_value = fake_completion

        response = client.post(
            "/ai-support",
            json={"name": "Aarush", "question": "Where is my order?"},
        )

    assert response.status_code == 200
    assert response.json() == {"name": "Aarush", **fake_answer}
    create_completion.assert_called_once()
def test_ai_support_returns_503_when_groq_is_unreachable():
    with patch("main.Groq") as mock_groq:
        create_completion = mock_groq.return_value.chat.completions.create
        create_completion.side_effect = APIConnectionError(
            request=httpx.Request("POST", "https://api.groq.com/")
        )

        response = client.post(
            "/ai-support",
            json={"question": "Where is my order?"},
        )

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Could not connect to the AI service. Please try again later."
    }
def test_ai_support_returns_502_for_invalid_groq_reply():
    fake_answer = {
        "category": "shipping",
        "reply": "Please contact the store for shipment details.",
    }
    fake_message = SimpleNamespace(content=json.dumps(fake_answer))
    fake_completion = SimpleNamespace(
        choices=[SimpleNamespace(message=fake_message)]
    )

    with patch("main.Groq") as mock_groq:
        create_completion = mock_groq.return_value.chat.completions.create
        create_completion.return_value = fake_completion

        response = client.post(
            "/ai-support",
            json={"question": "Where is my order?"},
        )

    assert response.status_code == 502
    assert response.json() == {
        "detail": "The AI service returned an invalid reply. Please try again later."
    }