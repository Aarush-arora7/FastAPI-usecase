from fastapi import FastAPI, HTTPException
from groq import Groq, RateLimitError, APIConnectionError, APIStatusError
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, StringConstraints, ValidationError

app = FastAPI()


class SupportRequest(BaseModel):
    name: str = "Anonymous"
    question: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1)
    ]


class SupportResponse(BaseModel):
    message: str
    question: str


class AISupportResponse(BaseModel):
    name: str
    category: Literal["delivery", "refund", "product", "other"]
    reply: str


class AIResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Literal["delivery", "refund", "product", "other"]
    reply: str


@app.get("/")
def home():
    return {"message": "my first API works"}


@app.get("/greet/{name}")
def greet(name: str):
    return {"message": f"Hello, {name}!"}


@app.get("/square/{number}")
def square(number: int):
    return {"number": number, "square": number * number}


@app.post("/support", response_model=SupportResponse)
def create_support_request(request: SupportRequest):
    return {
        "message": f"Thanks, {request.name}! We received your question.",
        "question": request.question
    }


@app.post("/ai-support", response_model=AISupportResponse)
def ai_support(request: SupportRequest):
    client = Groq()

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a customer support assistant. "
                        "Be polite and concise. Do not invent order details. "
                        "If you need more information, ask the customer. "
                        "You cannot access orders or check shipment status. "
                        "Do not claim that you can look up an order. "
                        "Ask the customer to contact the store's support team "
                        "for order-specific help. "
                        "Categorize the question as delivery, refund, product, "
                        "or other."
                        "When a reply depends on missing information, say what you cannot verify. "
                        "If the customer can provide the missing detail, ask for it specifically. "
                        "If they need to check with support, tell them what to ask for. "
                        "Only give timelines or confirm compatibility when the available information supports it."
                    )
                },
                {
                    "role": "user",
                    "content": request.question
                }
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "support_result",
                    "strict": True,
                    "schema": AIResult.model_json_schema()
                }
            }
        )

    except RateLimitError:
        raise HTTPException(
            status_code=429,
            detail="The AI service limit has been reached. Please try again later."
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to the AI service. Please try again later."
        )

    except APIStatusError:
        raise HTTPException(
            status_code=502,
            detail="The AI service returned an error. Please try again later."
        )

    try:
        result = AIResult.model_validate_json(
            response.choices[0].message.content
        )
    except ValidationError:
        raise HTTPException(
            status_code=502,
            detail="The AI service returned an invalid reply. Please try again later.",
        )

    return {
        "name": request.name,
        "category": result.category,
        "reply": result.reply,
    }