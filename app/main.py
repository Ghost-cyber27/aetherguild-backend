# imports 
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from .routes import auth, user, notification, quest, payment, contract
from .database.db import Base, engine

Base.metadata.create_all(bind=engine)

# Rate Limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(title="The Guild")

# attach limiter
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(quest.router)
app.include_router(notification.router)
app.include_router(payment.router)
app.include_router(contract.router)

# rate limiter exception handler
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler():
    return JSONResponse(
        status_code=429,
        content={"details": "Too many requests. Please slow down"},
    )


# testing purpose
@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    print("422 ERROR:", exc.errors())
    print("BODY:", exc.body)

    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )

@app.get("/")
def root():
    return {"message": "The GUild API running successfully..."}