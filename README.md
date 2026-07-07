# FastAPI Middleware Assignment

## Features

- Request Context Middleware
  - Reuses X-Request-ID if supplied
  - Generates UUID4 otherwise
  - Returns request ID in both response body and X-Request-ID header

- CORS Middleware
  - Allows only:
    - https://app-87qxk2.example.com
  - Supports OPTIONS preflight
  - Does not use wildcard origins

- Per-Client Rate Limiter
  - Uses X-Client-Id header
  - Allows 15 requests per 10 seconds
  - Returns HTTP 429 when limit is exceeded

## Installation

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

Server:

```
http://127.0.0.1:8000
```

Endpoint:

```
GET /ping
```