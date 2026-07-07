from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from collections import defaultdict, deque
import uuid
import time

app = FastAPI()

# -----------------------------
# CORS Configuration
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://app-87qxk2.example.com",
        "https://exam.sanand.workers.dev",
    ],
    allow_credentials=True,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

# -----------------------------
# Rate Limit Configuration
# -----------------------------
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
# Endpoint
# -----------------------------
@app.get("/ping")
async def ping(request: Request):
    return {
        "email": "24f1000895@ds.study.iitm.ac.in",
        "request_id": request.state.request_id
    }