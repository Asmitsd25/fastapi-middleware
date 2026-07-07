from fastapi import FastAPI, Request, Response
import uuid
import time
from collections import defaultdict, deque

app = FastAPI()

# Configuration
ALLOWED_ORIGIN = "https://app-87qxk2.example.com"

# If your exam page uses a different origin, add it here.
ALLOWED_ORIGINS = {
    ALLOWED_ORIGIN,
}

RATE_LIMIT = 15
WINDOW = 10  # seconds

client_requests = defaultdict(deque)


# -----------------------------
# Request Context Middleware
# -----------------------------
@app.middleware("http")
async def request_context_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID")

    if not request_id:
        request_id = str(uuid.uuid4())

    request.state.request_id = request_id

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    return response


# -----------------------------
# Rate Limiter Middleware
# -----------------------------
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_id = request.headers.get("X-Client-Id")

    if client_id:
        now = time.time()
        bucket = client_requests[client_id]

        while bucket and now - bucket[0] > WINDOW:
            bucket.popleft()

        if len(bucket) >= RATE_LIMIT:
            return Response(
                content="Too Many Requests",
                status_code=429
            )

        bucket.append(now)

    return await call_next(request)


# -----------------------------
# CORS Middleware
# -----------------------------
@app.middleware("http")
async def cors_middleware(request: Request, call_next):
    origin = request.headers.get("Origin")

    # Handle preflight request
    if request.method == "OPTIONS":
        response = Response(status_code=200)
    else:
        response = await call_next(request)

    if origin in ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = (
            "X-Request-ID, X-Client-Id, Content-Type"
        )
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Vary"] = "Origin"

    return response


# -----------------------------
# Endpoint
# -----------------------------
@app.get("/ping")
async def ping(request: Request):
    return {
        "email": "24f1000895@ds.study.iitm.ac.in",
        "request_id": request.state.request_id
    }