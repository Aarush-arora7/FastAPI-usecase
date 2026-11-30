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