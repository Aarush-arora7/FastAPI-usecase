from fastapi import FastAPI, HTTPException
from groq import Groq, RateLimitError, APIConnectionError, APIStatusError
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, StringConstraints, ValidationError
from pathlib import Path
from fastapi.responses import FileResponse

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

@app.get("/demo", response_class=FileResponse)
def support_demo():
    return FileResponse(
        Path(__file__).with_name("support.html"),
        media_type="text/html",
    )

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
                    "You are a customer support assistant. Be polite, concise, and specific. "
                    "Answer the customer's main question first. "

                    "Classify the ticket as delivery, refund, product, or other. "
                    "If several topics appear, classify by the main action the customer "
                    "explicitly requests. Use other if none of the three categories fits. "

                    "You cannot access orders, track shipments, check refund status, or "
                    "perform actions on the customer's behalf. Do not invent order details, "
                    "store policies, or timelines. For order-specific help, direct the "
                    "customer to the store's support team and explain what to ask them. "

                    "For product questions, distinguish details the customer supplied from "
                    "details you would need to verify. Do not assume that an unspecified "
                    "product or variant has a particular feature or specification. "

                    "For compatibility questions, identify the items being used together "
                    "and the requirements that matter for the requested use. Depending on "
                    "the product, these may include the exact model or variant, connector, "
                    "dimensions, supported standard, power rating, software version, or "
                    "region. Ask only for details that could change the answer. "

                    "Keep each specification attached to the item the customer described. "
                    "Do not transfer a rating, feature, or requirement from one item to "
                    "another. A matching connector, brand, or product name alone is "
                    "insufficient to confirm compatibility. "

                    "Confirm compatibility or incompatibility only when the available "
                    "details establish it. If a required detail is missing or ambiguous, "
                    "state what you cannot determine and ask a focused follow-up question. "
                    "When useful, explain what to check on the label, product listing, "
                    "or manufacturer documentation. If you give a conditional answer, "
                    "make the condition explicit. "
),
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