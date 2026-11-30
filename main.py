from fastapi import FastAPI 
from pydantic import BaseModel, Field
app= FastAPI()
class SupportRequest(BaseModel):
    name: str = "Anonymous"
    question: str = Field(min_length=1)

class SupportResponse(BaseModel):
    message: str
    question: str

@app.get("/")
def home():
    return {"message": "my first API works"}

@app.get("/greet/{name}")
def greet(name: str):
    return {"message": f"Hello, {name}!"}

@app.get("/square/{number}")
def square(number:int):
    return {"number": number, "square": number * number}

@app.post("/support", response_model=SupportResponse)
def create_support_request(request: SupportRequest):
    return {
        "message": f"Thanks, {request.name}! We received your question.",
        "question": request.question
    }