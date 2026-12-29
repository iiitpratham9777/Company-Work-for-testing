from fastapi import FastAPI
from app.api.routes import auth, chat
from app.middleware.request_id import RequestIDMiddleware

app = FastAPI(title="NL2SQL Analytics Agent", version="1.0.0")

app.add_middleware(RequestIDMiddleware)
app.include_router(auth.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok"}
