# My First FastAPI Application

This is a FastAPI application that receives requests and returns JSON responses.
It validates incoming data, checks for required fields, and provides a default
name when one is not supplied.

## Routes

- `GET /` — returns a welcome message.
- `GET /greet/{name}` — returns a greeting for the supplied name.
- `GET /square/{number}` — returns the number and its square.
- `POST /support` — receives a name and question, then confirms that the
  question was received. The name defaults to `Anonymous` if omitted.

## Run the project

Create a virtual environment and install the dependencies:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the server:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` to explore and test the API.

## AI support endpoint

`POST /ai-support` accepts a customer name and question. It uses Groq
to categorize the question as delivery, refund, product, or other, and
returns a suggested support reply.

The assistant cannot access real orders or process refunds.

### Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Set the `GROQ_API_KEY` environment variable.
3. Start the app: `python -m uvicorn main:app --reload`
4. Open `http://127.0.0.1:8000/docs` and test `/ai-support`.

## Support classifier evaluation

Run `python evaluate_support.py` with `GROQ_API_KEY` set in your terminal.

The script sends eight labeled support questions to `/ai-support` and
compares the returned categories with the expected labels in `eval_cases.json`.
It also reports request errors.

Baseline on this evaluation set: 8/8 correct, 0 request errors.