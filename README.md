# AI Support Desk

A FastAPI demo that classifies customer questions as delivery, refund, product,
or other and drafts a suggested reply. It uses Groq to generate the response and
Pydantic to validate its structure.

[Try the live demo](https://fastapi-usecase.onrender.com/demo)

Try asking **“Will this USB-C charger work with my 65 W laptop?”** The assistant
should ask for the charger model or its power rating before confirming
compatibility. The demo has no access to real orders, shipments, or refunds.

## Run locally on Windows

From the repository folder, run these commands in PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:GROQ_API_KEY = "your-groq-api-key"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open the [local demo](http://127.0.0.1:8000/demo) or the
[interactive API docs](http://127.0.0.1:8000/docs).

## API

Send a JSON body to `POST /ai-support`. The optional `name` field defaults to
`Anonymous`.

```json
{"question": "Can I return an item I bought last week?"}
```

The response contains `name`, `category`, and `reply`.

## Evaluate classification

With `GROQ_API_KEY` set, run:

```powershell
.\.venv\Scripts\python.exe evaluate_support.py
```

The script compares the predicted categories with the labels in `eval_cases.json`
and reports request errors. The recorded baseline was **8/8 correct with
0 request errors** on those eight examples.